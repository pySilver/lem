"""What `propose` writes and gives: the record with the proposal, the pull request and the
phase `open`, and the outcome an agent and the owner read (the pull request's number and
address, and green or each reason it is not)."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import changes, pr_sync
from lem.model.landing import green_shown, merge_approval
from lem.records.base import Frozen
from lem.records.journal.landing import NotGreen
from lem.records.journal.proposal import ProposalNoted
from lem.records.landing.propose import OwnerMerge
from lem.records.landing.record import Pull

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead, Proposed, Standing
    from lem.records.record import Record


class Made(Frozen, frozen=True, kw_only=True):
    """What `propose` gives: the pull request's number and address, green or each reason it
    is not, whether it is careful, who merges it, the tip and the branch, and the text's
    path in the task's folder."""

    task: str
    pull: Pull
    green: bool
    reasons: tuple[str, ...]
    careful: bool
    who_acts: str
    tip: str
    branch: str
    text: str
    synced: str | None = None
    owner_merge: OwnerMerge | None = None


def opened(
    record: Record,
    *,
    made: Proposed,
    pull: Pull,
    approval: Standing | None,
    read: MergeRead | None = None,
) -> Record:
    """The record with the proposal, the pull request and the phase `open`, and the owner's
    approval after it (`proposal_carry.approval`); a request that is not green names its
    reasons in the journal."""
    proposal = ProposalNoted(
        at=made.at,
        tip=made.tip,
        green=made.green,
        reasons=made.reasons,
        review_carry=pr_sync.reviewed(record.landing, made) if record.landing else None,
        merge_review=made.merge_review,
        owner_merge=made.owner_merge,
    )
    changed = changes.landing(
        record,
        proposed=made,
        pull=pull,
        phase="open",
        draft=None,
        refused=None,
        unconfirmed=(),
    )
    changed = carried(changed, approval, read)
    changed = changes.noted(changed, proposal)
    if made.reasons:
        entry = NotGreen(at=made.at, tip=made.tip, reasons=made.reasons)
        changed = changes.noted(changed, entry)
    return changes.moved(changed, "open", f"pull request {pull.url}", made.at)


def carried(
    record: Record, approval: Standing | None, read: MergeRead | None
) -> Record:
    """Save the carried read and the owner's approval after the proposal: moved to its tip,
    or gone (`merge_approval.moved`), and the moment of his first approval that a conflict's
    resolution ended (`merge_approval.first_of`), read before the approval is replaced."""
    landing = record.landing
    if landing is None:
        return record
    reads = landing.reads if read is None else (*landing.reads, read)
    first = merge_approval.first_of(landing, approval)
    changed = replace(landing, standing=approval, reads=reads, first_approval=first)
    return replace(record, landing=changed)


def given(record: Record, made: Proposed, where: tuple[Pull, str]) -> Made:
    """The outcome of the proposal: the pull request and the branch it is on, with each
    reason as a person reads it (`green_shown.shown`)."""
    pull, branch = where
    return Made(
        task=record.task.slug,
        pull=pull,
        green=made.green,
        reasons=green_shown.shown(record, made.reasons),
        careful=made.careful,
        who_acts=made.who_acts,
        tip=made.tip,
        branch=branch,
        text=made.text or "",
        synced=pr_sync.summary(record, made),
        owner_merge=made.owner_merge,
    )


def said(made: Made) -> str:
    """The line for the owner: the pull request's address, and green or each reason."""
    address = made.pull.url
    if made.green:
        line = f"pull request {address}: green"
    else:
        listed = "; ".join(made.reasons)
        line = f"pull request {address}: not green: {listed}"
    return f"{line}; {made.synced}" if made.synced else line
