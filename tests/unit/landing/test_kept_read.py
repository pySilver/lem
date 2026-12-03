"""The read that counts on a moved base, inside the model (`model/landing/kept_read.py` `kept`,
`counts`, `called`; `counted_read.counted`; `merge.CALLED`): which read is kept on a base tree
that no read covers, and which earlier read called the owner. What the owner sees of the same
records is in `test_moved_base_call.py`, `test_moved_base_owners_word.py`,
`test_moved_base_unusable.py` and `test_earlier_call.py`, which hold the criteria."""

from msgspec.structs import replace

from lem.model.landing import counted_read, kept_read, merge, mergeread
from unit.landing.merges import MOVED, MOVED_TREE, alone, facing, moved, opened
from unit.landing.moved_owner import (
    CALL,
    EARLIER,
    LAND_OWNER,
    MERGE_ON_MOVED,
    THIRD,
    THIRD_TREE,
    UNUSABLE,
)
from unit.landing.worlds import MOMENT, OPENED, READ


def test_a_call_counts_on_each_base_it_moves_to() -> None:
    record = alone(reads=(CALL,))
    third = facing(base=THIRD, base_tree=THIRD_TREE)
    assert counted_read.counted(record, facing()) == CALL
    assert counted_read.counted(record, moved()) == CALL
    assert counted_read.counted(record, third) == CALL


def test_a_merge_read_counts_on_a_moved_base_when_his_word_or_settings_make_it_his() -> (
    None
):
    reviews = opened()
    reviews = replace(reviews, task=replace(reviews.task, owner_review=MOMENT))
    assert counted_read.counted(reviews, moved()) == READ
    assert counted_read.counted(reviews, facing()) == READ
    assert counted_read.counted(opened(), moved(rules=LAND_OWNER)) == READ


def test_a_merge_read_of_the_merge_agents_counts_on_no_moved_base() -> None:
    record = opened()
    landing = record.landing
    assert landing is not None
    assert counted_read.counted(record, moved()) is None
    assert kept_read.kept(landing, MOVED_TREE, owners=False) is None
    assert kept_read.counts(landing, MOVED_TREE, owners=True) == READ


def test_two_unusable_answers_count_on_a_moved_base() -> None:
    record = opened(reads=(UNUSABLE,))
    landing = record.landing
    assert landing is not None
    assert counted_read.counted(record, moved()) == UNUSABLE
    assert kept_read.kept(landing, MOVED_TREE, owners=False) == UNUSABLE


def test_two_unusable_answers_on_a_moved_base_say_another_round_and_are_not_kept() -> (
    None
):
    another = replace(
        UNUSABLE, base=MOVED, base_tree=MOVED_TREE, base_call=mergeread.ROUND
    )
    record = opened(reads=(another,))
    landing = record.landing
    assert landing is not None
    assert (
        counted_read.counted(record, facing(base=THIRD, base_tree=THIRD_TREE)) is None
    )
    assert kept_read.kept(landing, THIRD_TREE, owners=True) is None


def test_a_read_that_says_another_round_is_not_kept_once_a_passed_run_answers_it() -> (
    None
):
    another = replace(
        UNUSABLE, base=MOVED, base_tree=MOVED_TREE, base_call=mergeread.ROUND
    )
    checked = replace(OPENED["checked"], base=MOVED, base_tree=MOVED_TREE)
    record = opened(reads=(another,), checked=checked)
    landing = record.landing
    assert landing is not None
    assert mergeread.another_round(landing) is None
    assert kept_read.kept(landing, THIRD_TREE, owners=True) is None
    assert (
        counted_read.counted(record, facing(base=THIRD, base_tree=THIRD_TREE)) is None
    )


def test_the_earlier_call_is_merge_called_on_every_base() -> None:
    record = opened(reads=(CALL, MERGE_ON_MOVED))
    landing = record.landing
    assert landing is not None
    assert merge.CALLED == EARLIER
    assert kept_read.called(landing, careful=False) == CALL
    assert merge.authority(record, moved()) == merge.CALLED
    assert merge.authority(record, moved(), verdict=False) == merge.CALLED
    third = facing(base=THIRD, base_tree=THIRD_TREE)
    assert counted_read.counted(record, third) == MERGE_ON_MOVED


def test_a_gap_call_the_session_owns_is_not_called() -> None:
    gapped = replace(CALL, why="Gap: add a test", gap="add a test")
    careful = replace(OPENED["proposed"], careful=True)
    record = opened(proposed=careful, reads=(gapped, MERGE_ON_MOVED))
    landing = record.landing
    assert landing is not None
    assert kept_read.called(landing, careful=True) is None


def test_a_read_that_says_another_round_is_not_called() -> None:
    another = replace(CALL, base=MOVED, base_tree=MOVED_TREE, base_call=mergeread.ROUND)
    later = replace(MERGE_ON_MOVED, base="5" * 40, base_tree="6" * 40)
    landing = opened(reads=(READ, another, later)).landing
    assert landing is not None
    assert kept_read.called(landing, careful=False) is None


def test_a_read_of_another_tip_is_not_called() -> None:
    older = replace(CALL, tip="7" * 40)
    landing = opened(reads=(older, READ)).landing
    assert landing is not None
    assert kept_read.called(landing, careful=False) is None


def test_the_last_read_alone_is_not_called() -> None:
    landing = opened(reads=(CALL,)).landing
    assert landing is not None
    assert kept_read.called(landing, careful=False) is None
