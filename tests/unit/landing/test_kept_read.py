"""The read kept on a moved base (`model/landing/kept_read.py` `kept`, `counts`, `called`;
`counted_read.counted`; `merge.py` `authority`, `due`; `phases.opened`): a merge that is the
owner's stays his when origin's base moves, with no fresh read of the merge agent, and an
earlier read that called him keeps the merge his whatever a later read says. A merge that was
the merge agent's still takes a fresh read. The records are of today's form."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import reconcile
from lem.kernel.errors import Refusal
from lem.model.landing import (
    counted_read,
    kept_read,
    merge,
    merge_approval,
    mergeread,
    phases,
)
from lem.model.landing.merge_standing import kept
from lem.model.landing.world import Rules
from lem.model.owner import merging
from lem.model.owner.looks import Look, MergeBasis
from unit.landing.merges import (
    BY_MERGER,
    BY_OWNER,
    MOVED,
    MOVED_TREE,
    alone,
    code_of,
    facing,
    moved,
    opened,
)
from unit.landing.worlds import MOMENT, OPENED, READ, TREE

if TYPE_CHECKING:
    from lem.model.landing.world import Due, World
    from lem.records.record import Record

LAND_OWNER = Rules(base="main", land="owner", commands=("true",))
# A call of the merge agent for a reason of its own, on the checks' base T1.
CALL = replace(READ, verdict="call", why="The phone layout needs the owner's eye.")
# The second answer of the merge agent that Lem could not record, on T1.
UNUSABLE = replace(
    READ, verdict=None, attempts=2, why="the reply has no verdict line", no_answer=False
)
# A read of the same tip on the moved base T2 that says merge.
MERGE_ON_MOVED = replace(
    READ, base=MOVED, base_tree=MOVED_TREE, base_call="safe", why="Only docs moved."
)
# Origin's base after a third task merged: T3.
THIRD = "3" * 40
THIRD_TREE = "4" * 40


def owners_merge(found: Due) -> bool:
    """Whether `found` is the owner's merge, which `lem land next` names."""
    return (found.step, found.by) == ("merge", "owner")


def stays_his(record: Record, before: World, after: World) -> None:
    """The owner's merge on the base `before`, and the same on the moved base `after`: no
    read covers `after`, the read of `before` counts there, and no fresh read is due."""
    landing = record.landing
    assert landing is not None
    assert owners_merge(phases.due(record, before))
    assert mergeread.latest(landing, after.base_tree) is None
    assert counted_read.counted(record, after) == counted_read.counted(record, before)
    assert owners_merge(phases.due(record, after))
    assert code_of(merge.decide(record, after, BY_MERGER, TREE)) in {
        "base",
        "merger-rule",
    }


# ---- criterion 1: a read that called the owner ----


def test_a_call_on_a_request_that_is_not_green_stays_his_when_the_base_moves() -> None:
    record = alone(reads=(CALL,))
    stays_his(record, facing(), moved())
    assert counted_read.counted(record, moved()) == CALL
    assert phases.due(record, moved()).why == f"the owner merges it: {merge.NOT_GREEN}"


def test_a_call_stays_his_when_the_base_moves_twice() -> None:
    record = alone(reads=(CALL,))
    third = facing(base=THIRD, base_tree=THIRD_TREE)
    stays_his(record, moved(), third)
    assert counted_read.counted(record, third) == CALL


# ---- criterion 2: his word or his settings ----


def test_a_merge_he_said_he_reviews_stays_his_when_the_base_moves() -> None:
    record = opened()
    record = replace(record, task=replace(record.task, owner_review=MOMENT))
    assert merge.authority(record, facing(), verdict=False) == merge.REVIEWS
    stays_his(record, facing(), moved())
    assert counted_read.counted(record, moved()) == READ


def test_a_merge_his_settings_give_him_stays_his_when_the_base_moves() -> None:
    record = opened()
    before = facing(rules=LAND_OWNER)
    after = moved(rules=LAND_OWNER)
    assert merge.authority(record, before, verdict=False) == merge.LAND_OWNER
    stays_his(record, before, after)
    assert counted_read.counted(record, after) == READ


# ---- criterion 4, kept as today: a merge that was the merge agent's ----


def test_a_merge_that_was_the_merge_agents_takes_a_fresh_read_on_a_moved_base() -> None:
    record = opened()
    assert merge.due(record, facing()).by == "merger"
    assert counted_read.counted(record, moved()) is None
    assert phases.due(record, moved()).step == "merge-review"


# ---- criterion 5: two unusable answers ----


def test_two_unusable_answers_stay_his_when_the_base_moves() -> None:
    record = opened(reads=(UNUSABLE,))
    assert mergeread.settled(UNUSABLE)
    stays_his(record, facing(), moved())
    assert counted_read.counted(record, moved()) == UNUSABLE
    assert phases.due(record, moved()).why == f"the owner merges it: {merge.CALLS}"


def test_two_unusable_answers_on_a_moved_base_say_another_round_and_are_not_kept() -> (
    None
):
    another = replace(
        UNUSABLE, base=MOVED, base_tree=MOVED_TREE, base_call=mergeread.ROUND
    )
    record = opened(reads=(another,))
    third = facing(base=THIRD, base_tree=THIRD_TREE)
    assert counted_read.counted(record, third) is None
    assert phases.due(record, third).step == "start"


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
    third = facing(base=THIRD, base_tree=THIRD_TREE)
    assert kept_read.kept(landing, THIRD_TREE, owners=True) is None
    assert counted_read.counted(record, third) is None
    assert phases.due(record, third).step == "merge-review"


# ---- criterion 3: his merge on the moved base rebases and checks first ----


def test_his_merge_of_a_kept_call_on_the_moved_base_rechecks_before_it_merges() -> None:
    record = alone(reads=(CALL,))
    world = moved()
    assert owners_merge(phases.due(record, world))
    refused = merge.decide(record, world, BY_OWNER, TREE)
    assert isinstance(refused, Refusal)
    assert refused.code == "base"
    assert "needs checks on its new base" in refused.why
    held = kept(record, refused, BY_OWNER, MOMENT)
    assert held is not None
    after = reconcile.stood(record, held=held)
    assert merge_approval.stands(after, world).standing is not None
    seen = Look(
        record=after, basis=MergeBasis(tree=MOVED_TREE, base=MOVED, land="agent")
    )
    assert merging.merge_wait(seen) == merging.RELANDS


# ---- criterion 7: an earlier read that called the owner ----


def test_a_merge_read_on_a_moved_base_after_a_call_leaves_the_merge_his() -> None:
    record = opened(reads=(CALL, MERGE_ON_MOVED))
    world = moved()
    landing = record.landing
    assert landing is not None
    assert mergeread.latest(landing, MOVED_TREE) == MERGE_ON_MOVED
    assert kept_read.called(landing, careful=False) == CALL
    assert merge.authority(record, world) == merge.CALLED
    assert merge.authority(record, world, verdict=False) == merge.CALLED
    assert owners_merge(phases.due(record, world))
    assert code_of(merge.decide(record, world, BY_MERGER, TREE)) == "merger-rule"
    third = facing(base=THIRD, base_tree=THIRD_TREE)
    assert counted_read.counted(record, third) == MERGE_ON_MOVED
    assert owners_merge(phases.due(record, third))


def test_a_merge_read_on_the_same_base_after_a_call_leaves_the_merge_his() -> None:
    again = replace(READ, why="It is fine after all.")
    record = opened(reads=(CALL, again))
    assert merge.authority(record, facing()) == merge.CALLED
    assert code_of(merge.decide(record, facing(), BY_MERGER, TREE)) == "merger-rule"


def test_a_gap_call_the_session_owns_is_no_earlier_call() -> None:
    gapped = replace(CALL, why="Gap: add a test", gap="add a test")
    careful = replace(OPENED["proposed"], careful=True)
    record = opened(proposed=careful, reads=(gapped, MERGE_ON_MOVED))
    landing = record.landing
    assert landing is not None
    assert kept_read.called(landing, careful=True) is None
    assert merge.authority(record, moved()) is None
    assert merge.due(record, moved()).by == "merger"


def test_a_read_that_says_another_round_is_no_earlier_call() -> None:
    another = replace(CALL, base=MOVED, base_tree=MOVED_TREE, base_call=mergeread.ROUND)
    later = replace(MERGE_ON_MOVED, base="5" * 40, base_tree="6" * 40)
    record = opened(reads=(READ, another, later))
    landing = record.landing
    assert landing is not None
    assert kept_read.called(landing, careful=False) is None


def test_a_read_of_another_tip_is_no_earlier_call() -> None:
    older = replace(CALL, tip="7" * 40)
    record = opened(reads=(older, READ))
    landing = record.landing
    assert landing is not None
    assert kept_read.called(landing, careful=False) is None
    assert merge.authority(record, facing()) is None


def test_the_last_read_alone_is_no_earlier_call() -> None:
    record = opened(reads=(CALL,))
    landing = record.landing
    assert landing is not None
    assert kept_read.called(landing, careful=False) is None
    assert merge.authority(record, facing()) == merge.CALLS
