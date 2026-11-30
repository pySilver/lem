"""The merge call on record, while GitHub has it or the reply is missing; and why the board
offers no merge of a proposal: the landing's own refusal, or a branch whose tip git did not read
at this request, since a merge is offered only for a tip the board read."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing import merge, merge_evidence
from lem.records.landing.merge import MergeAccepted, MergeIntent

if TYPE_CHECKING:
    from lem.board.views.world import Seen
    from lem.records.record import Record

UNREAD = "tip-unread"


def current(record: Record) -> MergeIntent | MergeAccepted | None:
    """What the landing recorded before the call or when GitHub took it."""
    landing = record.landing
    if record.task.status != "open" or landing is None:
        return None
    return landing.intent or landing.accepted


def said(record: Record) -> str | None:
    """What the owner sees while the board offers no new merge."""
    match current(record):
        case MergeIntent():
            return "Check the pull request on GitHub"
        case MergeAccepted():
            return "GitHub has the merge in its queue."
    return None


def proposal_refusal(seen: Seen) -> Refusal | None:
    """The landing's refusal from the proposal and the branch facts the board knows; when git
    was asked for the branch's tip and found none, the refusal that says so."""
    record = seen.record
    proposed = merge.opened(record)
    if isinstance(proposed, Refusal):
        return proposed
    if seen.unread_tip:
        return unread(record)
    tip = seen.head.sha if seen.head else proposed.tip
    return merge_evidence.careful_refusal(record) or merge_evidence.changed_tip(
        record, proposed, tip
    )


def proposal_fix(seen: Seen) -> str | None:
    """What the owner does when the pull request cannot merge as proposed."""
    if seen.record.task.status != "open":
        return None
    refused = proposal_refusal(seen)
    return None if refused is None else f"{refused.why}. {refused.fix}."


def unread(record: Record) -> Refusal:
    """No merge for a branch whose tip git did not read."""
    branch = record.task.branch or "the task's branch"
    return Refusal(
        UNREAD,
        f"The tip of {branch} did not read in git, and a merge is offered only for a tip "
        "the board read",
        f"Lem offers the merge again once git finds {branch}",
    )
