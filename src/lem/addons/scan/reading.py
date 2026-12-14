"""What a run of the scan reads of the checkouts of the machine's list (`board/workspaces.py`):
each checkout whose folder is there, with its `since`, its transcripts and its undecided
proposals of the kind `scan`; each one it cannot read, with why; and the causes the scan filed in
each, open and waiting for the owner's pick in the scan's review or kept with an item that waits,
or which the reviewer refuted.

It reads and writes nothing in a checkout. An open cause is filed, so the scan files the same
cause no second time while the owner has not answered (the plan of 2026-12-13, decision 11). A
cause whose item is done (gone), or that he dropped, or that the judge closed as fixed, is not
given, so a finding of that cause goes to the reviewer as any other (the plan of 2026-12-08,
decisions 22 and 23).
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.addons.proposals import listing
from lem.addons.proposals.listed import PassedOne, RefutedOne
from lem.addons.proposals.review_findings import OPEN
from lem.addons.scan import history, past, transcripts
from lem.board import workspaces
from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.records.scan_reads import Cause, Checkout, Unread
from lem.store import places

if TYPE_CHECKING:
    from lem.addons.proposals.listed import Listed, Read
    from lem.records.base import Moment

# Why a checkout of the list is not read when its folder is not there.
GONE = "its folder is gone"
KIND = "scan"

type Causes = tuple[Cause, ...]
type Outcome = tuple[Checkout, Causes, Causes] | Unread


class Reads(Frozen, frozen=True, kw_only=True):
    """What a run reads: each checkout, each it cannot read, and the filed and refuted
    causes."""

    checkouts: tuple[Checkout, ...]
    gone: tuple[Unread, ...]
    filed: tuple[Cause, ...]
    refuted: tuple[Cause, ...]


def filed_of(path: str, one: PassedOne) -> Cause | None:
    """The cause of the scan's pass `one` of the checkout `path` while it is filed: open, with
    no item, or with its item there (kept, or written by an earlier release); None else."""
    if one.kind != KIND:
        return None
    if one.review == OPEN:
        return cause_of(path, one, None, None)
    return cause_of(path, one, one.item_path, None) if one.there else None


def causes_of(path: str, listed: Read) -> tuple[Causes, Causes]:
    """The scan's causes of the checkout `path` that are filed (open, or whose item waits),
    and those refuted."""
    passed = (one for one in listed.passed if isinstance(one, PassedOne))
    filed = (filed_of(path, one) for one in passed)
    waits = tuple(one for one in filed if one is not None)
    refuted = (one for one in listed.refuted if isinstance(one, RefutedOne))
    said = tuple(
        cause_of(path, one, None, one.reason) for one in refuted if one.kind == KIND
    )
    return waits, said


def cause_of(
    path: str, one: Listed, item_path: str | None, reason: str | None
) -> Cause:
    """The cause of the proposal `one` of the checkout `path`."""
    return Cause(
        checkout=path, name=one.name, move=one.move, item_path=item_path, reason=reason
    )


def read_one(
    named: tuple[str, str], kept: history.Kept, until: Moment
) -> tuple[Checkout, Read]:
    """The checkout of `named`, its name and path, as the run reads it, and its proposals;
    refused when its state folder does not read."""
    state = Path(named[1]) / places.STATE
    since = past.since_of(kept, named[1])
    listed = listing.listed(state)
    checkout = Checkout(
        name=named[0],
        path=named[1],
        since=since,
        until=until,
        transcripts=transcripts.transcripts_of(state, since),
        undecided=tuple(one.name for one in listed.undecided if one.kind == KIND),
    )
    return checkout, listed


def outcome_of(named: tuple[str, str], kept: history.Kept, until: Moment) -> Outcome:
    """The checkout of `named` as the run reads it, with its causes, or why it is not read."""
    path = named[1]
    if not Path(path).is_dir():
        return Unread(path=path, why=GONE)
    try:
        checkout, listed = read_one(named, kept, until)
    except Refusal as refusal:
        return Unread(path=path, why=refusal.why)
    return (checkout, *causes_of(path, listed))


def reads_of(home: Path, kept: history.Kept, until: Moment) -> Reads:
    """Each checkout of the machine's list as the run reads it, and each it cannot read."""
    listed = workspaces.named(workspaces.listed(home), "")
    outcomes = [outcome_of(named, kept, until) for named in listed]
    read = [one for one in outcomes if not isinstance(one, Unread)]
    return Reads(
        checkouts=tuple(one[0] for one in read),
        gone=tuple(one for one in outcomes if isinstance(one, Unread)),
        filed=tuple(cause for one in read for cause in one[1]),
        refuted=tuple(cause for one in read for cause in one[2]),
    )
