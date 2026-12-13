"""The one authority that holds a task's place in the merge line (`merge_front.py`;
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 1): the owner's
approval that stands (`merge_approval.stands`), or the merge agent's read of the proposed tip
that says merge, for a request the merge agent may merge (`merge.authority` with no verdict).

The two are kept apart (`Authority.by`): the merge agent's read is never his approval (the
ruling "Nobody else's word is his"), and only his approval writes or keeps a `Standing`. The
read that counts is the newest settled read of the proposed tip (`mergeread.latest`, of any
base), never the read on origin's base now, which a moved base never has. A refusal of the
proposed tip on record but Lem's own for a moved base (GitHub's, for a head it refused) ends
the read's hold, as it ends his approval (`merge_approval_keys.held`). A task waits in the line
by the moment of its first authority: his approval's moment, which each carry keeps
(`merge_approval.moved`), and for the merge agent the moment of the first read of the chain
that each carry over a rebase or a repair names (`MergeRead.carried_from`), never a carried
read's own moment, which is the moment of the carry (`carry.moved`). His approval after a
conflict's resolution ended an earlier one ranks by the moment of the earlier one, which the
landing keeps (`Landing.first_approval`, decision 28), so that the task comes back before each
task approved after it.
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
    """Whose word holds the task's place in the merge line (`by`: the owner's approval that
    stands, else the merge agent's read), the moment of its first authority, by which it ranks
    (`at`), and the moment since which the authority on record holds (`since`), from which a
    round on the moved base counts as its run (`merge_recheck.rechecks`). The two differ only
    for his approval after a conflict's resolution ended an earlier one, which ranks by the
    earlier one (`Landing.first_approval`)."""

    by: By
    at: Moment
    since: Moment


def of(record: Record, land: Land) -> Authority | None:
    """The authority of this task's merge in the merge line, read from the record alone, with
    `land` as the settings give `branch.land` (None where its reader read no settings: the
    proposal's own view of who merges, as `merge.authority` reads it); None when neither the
    owner's approval stands nor the merge agent's read clears it. His approval that stands
    ranks by the moment of his first approval that a conflict's resolution ended, while the
    landing keeps it (`merge_approval.first_of`)."""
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
