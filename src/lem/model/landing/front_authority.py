"""The one authority that holds a task's place in the merge line (`merge_front.py`): the owner's
approval that stands (`merge_approval.stands`), or the merge agent's read of the proposed tip
that says merge, for a request the merge agent may merge (`merge.authority` with no verdict).

Only the owner's approval writes or keeps a `Standing`. The read that counts is the newest
settled read of the proposed tip (`mergeread.latest`, of any base), never the read on origin's
base now, which a moved base never has. A refusal of the proposed tip on record but Lem's own
for a moved base (GitHub's, for a head it refused) ends the read's hold, as it ends his approval
(`merge_approval_keys.held`). Rank by the first approval or the start of the
`MergeRead.carried_from` chain, since a carry has its own later time. His approval after a
conflict's resolution ended an earlier one ranks by the moment of the earlier one, which the
landing keeps, so that the task comes back before each task approved after it.
"""

from typing import TYPE_CHECKING, Literal

from lem.model.landing import merge_approval, merge_authority, merge_careful, mergeread
from lem.records.base import Frozen, Moment
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead
    from lem.records.record import Record

type By = Literal["owner", "merger"]
type Land = Literal["agent", "owner"] | None


class Authority(Frozen, frozen=True, kw_only=True):
    """`by` names the owner or merge agent. Rank by `at` but count rechecks only from `since`
    (`merge_recheck.rechecks`). After a conflict a new approval can keep the earlier one's place
    (`Landing.first_approval`).
    """

    by: By
    at: Moment
    since: Moment


def of(record: Record, land: Land) -> Authority | None:
    """Read the standing approval or the merge agent's clearance from the record, else None. Use
    the proposal's view when settings are absent. `merge_approval.first_of` keeps the owner's
    place after conflict repair.
    """
    approval = merge_approval.stands(record).standing
    read = cleared(record, land)
    if approval is None:
        return None if read is None else Authority(by="merger", at=read, since=read)
    since = approval.at if read is None else min(approval.at, read)
    first = (record.landing or Landing()).first_approval
    at = since if first is None else min(since, first)
    return Authority(by="owner", at=at, since=since)


def cleared(record: Record, land: Land) -> Moment | None:
    """The moment of the first read of the chain that ends in the merge agent's newest read
    of the proposed tip, when that read says merge, no refusal of the proposed tip but Lem's
    own for a moved base is on record, and the merge agent may merge the request
    (`merge.authority` with no verdict); else None."""
    landing = record.landing or Landing()
    read = mergeread.latest(landing)
    if read is None or read.verdict != "merge" or refused(landing):
        return None
    if mergeread.criteria_changed(record, read):
        return None
    known = merge_careful.Known(land=land)
    if merge_authority.authority(record, verdict=False, known=known) is not None:
        return None
    return first(landing.reads, read).at


def refused(landing: Landing) -> bool:
    """Whether a refusal of the proposed tip is on record that is not Lem's own for a moved
    base: GitHub's, or the merge's own check."""
    found, proposed = landing.refused, landing.proposed
    if found is None or proposed is None or found.tip != proposed.tip:
        return False
    return (found.source, found.kind) != ("lem", "base")


def first(reads: tuple[MergeRead, ...], read: MergeRead) -> MergeRead:
    """The first read of the chain that ends in `read`: each carried read names the tip of the
    read it came from (`carried_from`), the newest read of that tip made no later than it."""
    found = read
    for _ in reads:
        source = found.carried_from
        earlier = [
            one
            for one in reads
            if source is not None and one.tip == source and one.at <= found.at
        ]
        if not earlier:
            return found
        found = earlier[-1]
    return found
