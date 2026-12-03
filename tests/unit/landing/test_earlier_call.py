"""An earlier read of the merge agent that called the owner keeps the merge of that tip his: no
later read, on the same base or another, gives the merge to the merge agent, and on each base
`lem land next` names his merge, his rows and his Inbox question stay, and no read is woken
for. A gap call that is the session's, a read that says another round, a read of another tip
and the last read alone are no earlier call. The records are of today's form, and the cases
name only what the app had before the kept read."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.duties import merge_wakes
from lem.model.landing import merge, mergeread, phases
from lem.model.owner import merging
from lem.model.owner.looks import Look
from unit.landing.merges import (
    BY_MERGER,
    MOVED,
    MOVED_TREE,
    code_of,
    facing,
    moved,
    opened,
)
from unit.landing.moved_owner import (
    CALL,
    EARLIER,
    MERGE_ON_MOVED,
    T2,
    T3,
    THIRD,
    THIRD_TREE,
    owners_merge,
    review,
    stays,
)
from unit.landing.worlds import MOMENT, OPENED, READ, REVIEWED, TREE

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead
    from lem.records.record import Record


def test_a_merge_read_on_a_moved_base_after_a_call_leaves_the_merge_his() -> None:
    record = opened(reads=(CALL, MERGE_ON_MOVED))
    world = moved()
    landing = record.landing
    assert landing is not None
    assert mergeread.latest(landing, MOVED_TREE) == MERGE_ON_MOVED
    assert merge.authority(record, world) == EARLIER
    assert merge.authority(record, world, verdict=False) == EARLIER
    assert phases.due(record, world).why == f"the owner merges it: {EARLIER}"
    assert code_of(merge.decide(record, world, BY_MERGER, TREE)) == "merger-rule"
    assert owners_merge(phases.due(record, facing(base=THIRD, base_tree=THIRD_TREE)))


def test_a_merge_read_on_the_same_base_after_a_call_leaves_the_merge_his() -> None:
    again = replace(READ, why="It is fine after all.")
    record = opened(reads=(CALL, again))
    assert merge.authority(record, facing()) == EARLIER
    assert code_of(merge.decide(record, facing(), BY_MERGER, TREE)) == "merger-rule"


def test_a_merge_read_after_a_call_leaves_his_row_on_every_base() -> None:
    record = opened(reads=(CALL, MERGE_ON_MOVED))
    landing = record.landing
    assert landing is not None
    on_moved = Look(record=record, basis=T2)
    assert merging.proposed_wait(on_moved, landing) == merging.OWNER
    shown = review(on_moved)
    assert shown is not None
    assert shown.why == EARLIER
    assert merge.authority(record, verdict=False) == EARLIER
    assert not merge_wakes.reads(record, T2)
    stays(record, T2, T3)


def test_a_gap_call_the_session_owns_is_no_earlier_call() -> None:
    gapped = replace(CALL, why="Gap: add a test", gap="add a test")
    careful = replace(OPENED["proposed"], careful=True)
    record = opened(proposed=careful, reads=(gapped, MERGE_ON_MOVED))
    assert merge.authority(record, moved()) is None
    assert merge.due(record, moved()).by == "merger"


# The full review of the standard track, which his careful word asks.
FULL_SET = (replace(REVIEWED, kind="full"),)


def worded(*reads: MergeRead) -> Record:
    """A green task on the standard track that the owner called careful after its first read,
    whose proposal made again holds his word and nothing else careful, with `reads`."""
    proposed = replace(OPENED["proposed"], careful=True, owner_careful=True)
    record = opened(proposed=proposed, reviews=FULL_SET, reads=reads)
    criteria = replace(record.task.criteria, size="full")
    return replace(
        record, task=replace(record.task, criteria=criteria, owner_careful=MOMENT)
    )


def test_a_gap_call_before_the_owners_careful_word_is_an_earlier_call() -> None:
    # The change was not careful when the read named its gap, so that call was the owner's;
    # his careful word never makes it count less.
    gapped = replace(CALL, why="Gap: add a test", gap="add a test")
    fresh = replace(READ, owner_careful=True)
    record = worded(gapped, fresh)
    assert merge.authority(record, facing()) == EARLIER
    assert code_of(merge.decide(record, facing(), BY_MERGER, TREE)) == "merger-rule"
    # The same gap named after his word was the session's, as in any careful change.
    session = worded(replace(gapped, owner_careful=True), fresh)
    assert merge.authority(session, facing()) is None


def test_a_read_that_says_another_round_is_no_earlier_call() -> None:
    another = replace(CALL, base=MOVED, base_tree=MOVED_TREE, base_call=mergeread.ROUND)
    later = replace(MERGE_ON_MOVED, base="5" * 40, base_tree="6" * 40)
    record = opened(reads=(READ, another, later))
    assert (
        merge.authority(record, facing(base=later.base, base_tree=later.base_tree))
        is None
    )


def test_a_read_of_another_tip_is_no_earlier_call() -> None:
    older = replace(CALL, tip="7" * 40)
    record = opened(reads=(older, READ))
    assert merge.authority(record, facing()) is None


def test_the_last_read_alone_is_no_earlier_call() -> None:
    record = opened(reads=(CALL,))
    assert merge.authority(record, facing()) == merge.CALLS
