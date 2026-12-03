"""The owner list's read that counts and the review his merge asks about, inside the model
(`model/owner/merging.py` `counted`; `merge_calls.calling`): on a moved base, the read kept for
the owner counts, and the review that calls him is the same as on the base before. What the
owner sees of the same records is in `tests/unit/landing/test_moved_base_call.py`,
`test_moved_base_owners_word.py`, `test_moved_base_unusable.py` and `test_earlier_call.py`,
which hold the criteria."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import merge
from lem.model.owner import merge_calls, merging
from lem.model.owner.looks import Look, MergeBasis
from unit.landing.merges import alone, opened
from unit.landing.moved_owner import CALL, MERGE_ON_MOVED, T1, T2, T3, UNUSABLE
from unit.landing.worlds import MOMENT, READ

if TYPE_CHECKING:
    from lem.records.record import Record


def calls_alike(record: Record, before: MergeBasis, after: MergeBasis) -> None:
    """The same review calls the owner on the base of `before` and on the moved base of
    `after`."""
    review = merge_calls.calling(Look(record=record, basis=after))
    assert review is not None
    assert review == merge_calls.calling(Look(record=record, basis=before))


def test_a_call_counts_and_calls_him_on_the_moved_base() -> None:
    record = alone(reads=(CALL,))
    calls_alike(record, T1, T2)
    assert merging.counted(Look(record=record, basis=T2)) == CALL


def test_a_merge_he_reviews_calls_him_on_the_moved_base() -> None:
    record = opened()
    record = replace(record, task=replace(record.task, owner_review=MOMENT))
    calls_alike(record, T1, T2)
    assert merging.counted(Look(record=record, basis=T2)) == READ


def test_a_merge_his_settings_give_him_calls_him_on_the_moved_base() -> None:
    calls_alike(opened(), replace(T1, land="owner"), replace(T2, land="owner"))


def test_a_merge_of_the_merge_agents_counts_no_read_on_a_moved_base() -> None:
    assert merging.counted(Look(record=opened(), basis=T2)) is None


def test_two_unusable_answers_call_him_on_the_moved_base() -> None:
    record = opened(reads=(UNUSABLE,))
    calls_alike(record, T1, T2)
    assert merging.counted(Look(record=record, basis=T2)) == UNUSABLE


def test_a_merge_read_after_a_call_calls_him_with_merge_called() -> None:
    record = opened(reads=(CALL, MERGE_ON_MOVED))
    review = merge_calls.calling(Look(record=record, basis=T2))
    assert review is not None
    assert review.why == merge.CALLED
    calls_alike(record, T2, T3)
