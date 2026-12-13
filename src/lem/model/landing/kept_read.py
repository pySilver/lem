"""The read kept on a base it does not cover, and an earlier read that called the owner
(`mergeread.py`, which says what covers a base).

The newest settled read of the proposed tip is kept on a base tree it does not cover when no read
of the tip says another round and its merge is not the merge agent's: its verdict is not `merge`
(a call, or the second answer that could not be recorded on a base that did not move), or the
landing rules make the merge the owner's with no verdict. The reasons that make a merge the
owner's do not come from the base, so a move of origin's base takes no fresh read for it, and a
gap a call names stays the task's session's. The read that counts on a base is the read that
covers it, else the kept read: every reader of whose step it is asks it (`counted_read.py` with
the world, `model/owner/merging.py` `counted` with the owner list's look). A read that says
another round is never kept, also once a passed run answered it (`read_round.py`): a fresh merge
agent reads the tip on the base as it is now. A read the merge agent made on a moved base with
two unusable answers says another round.

An earlier read of the tip that called the owner keeps the merge his whatever a later read of
any base says (`called`, a reason of `merge.authority`). A builder's resolution of a conflict
makes a new tip, whose reads alone `called` reads; so for a careful request, the merge that was
his before the resolution stays his (`before_resolution`): his approval on record then, which
the proposal of the resolved tip ended, or a read of the tip before it that called him.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.model.landing import merge_careful, merge_gap
from lem.model.landing.mergeread import ROUND, another_round, latest, settled

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead
    from lem.records.landing.record import Landing
    from lem.records.record import Record


def kept(landing: Landing, tree: str | None, *, owners: bool) -> MergeRead | None:
    """The newest settled read of the proposed tip (`mergeread.latest`, of any base) on the
    base tree `tree`, which it does not cover, when it stands there: it says no other round,
    answered or not (`read_round.answered`), no read of the tip says another round, and its
    verdict is not `merge`, or the landing rules make the merge the owner's with no verdict
    (`owners`, `merge.authority` with no verdict, as each reader computes it); else None."""
    newest = latest(landing)
    if newest is None or newest.base_tree == tree or newest.base_call == ROUND:
        return None
    if another_round(landing) is not None:
        return None
    return newest if owners or newest.verdict != "merge" else None


def counts(landing: Landing, tree: str | None, *, owners: bool) -> MergeRead | None:
    """The read that counts on the base tree `tree`: the read that covers it
    (`mergeread.latest`), else the kept read (`kept`); None when the merge agent reads that
    base first."""
    return latest(landing, tree) or kept(landing, tree, owners=owners)


def called(landing: Landing, *, careful: bool) -> MergeRead | None:
    """The newest earlier read of the proposed tip that called the owner: a settled read
    before the last settled read of the tip, whatever the owner's careful word (it asks more
    of a `merge`, never less of a call), that calls him (`calls`). `careful` says that the
    request is careful for a reason other than his word (`merge_careful.without_word`). None
    when no earlier read called him."""
    tip = landing.proposed.tip if landing.proposed else None
    ours = [read for read in landing.reads if read.tip == tip]
    found = list(filter(settled, ours))
    calling = partial(calls, landing, careful=careful)
    earlier = list(filter(calling, found[:-1]))
    return earlier[-1] if earlier else None


def calls(landing: Landing, read: MergeRead, *, careful: bool) -> bool:
    """Whether the settled read `read` called the owner: it says no other round and its
    verdict is not `merge`. A call that names a gap in a change that was careful when the
    read was made (`careful` for a reason other than the owner's word, or his word on the
    task then, `read.owner_careful`) while the task has no gap round does not: that gap is the
    task's session's (`merge_gap.due`, `merge_gap.session_step`). A gap call after the round
    does, and so does one made before the change was careful."""
    if read.base_call == ROUND or read.verdict == "merge":
        return False
    then = careful or read.owner_careful
    return not then or merge_gap.due(landing, read) is None


def before_resolution(landing: Landing, *, careful: bool) -> bool:
    """Whether the merge was the owner's before a builder's resolution moved the proposed
    tip: the proposal of the resolved tip ended his approval on record (`Proposed.owner_merge`
    ended), or a settled read of the tip before the resolution (`Resolution.before`) called him
    (`calls`). `careful` is as `called` takes it. False with no resolution of the proposed tip."""
    resolution, proposed = landing.resolution, landing.proposed
    if resolution is None or proposed is None:
        return False
    if resolution.before in {resolution.after, proposed.tip}:
        return False
    merge = proposed.owner_merge
    if merge is not None and merge.state == "ended":
        return True
    before = [
        read
        for read in landing.reads
        if read.tip == resolution.before and settled(read)
    ]
    return any(calls(landing, read, careful=careful) for read in before)


def resolved_his(record: Record) -> bool:
    """Whether the merge of this careful request stays the owner's after a builder's
    resolution of a conflict (`before_resolution`, with the request careful for a reason other
    than his word as `called` takes it); False for a request that is not careful."""
    landing = record.landing
    if landing is None or not merge_careful.careful(record):
        return False
    return before_resolution(landing, careful=merge_careful.without_word(record))
