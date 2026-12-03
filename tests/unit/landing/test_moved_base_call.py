"""A read of the merge agent that called the owner stands when origin's base moves: `lem land
next` names his merge, his rows and his Inbox question stay, the panel and his brief show the
same review, and no read of the merge agent is woken for. His merge of that tip on the moved
base rechecks before it merges, also beside a gap that the read names. The records are of
today's form, and the cases name only what the app had before the kept read."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import reconcile
from lem.app.owner import briefs
from lem.board.views.panel import heads
from lem.board.views.panel import review as panel_review
from lem.board.views.world import Seen
from lem.kernel.errors import Refusal
from lem.model.landing import merge, merge_approval, phases
from lem.model.landing.merge_standing import kept
from lem.model.owner import due as owner_due
from lem.model.owner import merging, waiting
from lem.model.owner.looks import Look, MergeBasis
from unit.landing.merges import (
    BY_OWNER,
    MOVED,
    MOVED_TREE,
    alone,
    facing,
    moved,
    opened,
)
from unit.landing.moved_owner import (
    CALL,
    NOW,
    T1,
    T2,
    THIRD,
    THIRD_TREE,
    owners_merge,
    stays,
    stays_his,
)
from unit.landing.worlds import MOMENT, OPENED, TREE

if TYPE_CHECKING:
    from lem.records.record import Record


# ---- criterion 1: a read that called the owner ----


def test_a_call_on_a_request_that_is_not_green_stays_his_when_the_base_moves() -> None:
    record = alone(reads=(CALL,))
    stays_his(record, facing(), moved())
    assert phases.due(record, moved()).why == f"the owner merges it: {merge.NOT_GREEN}"


def test_a_call_stays_his_when_the_base_moves_twice() -> None:
    record = alone(reads=(CALL,))
    stays_his(record, moved(), facing(base=THIRD, base_tree=THIRD_TREE))


def test_a_call_keeps_his_row_and_his_inbox_question_when_the_base_moves() -> None:
    record = alone(reads=(CALL,))
    stays(record, T1, T2)
    on_moved = Look(record=record, basis=T2)
    assert panel_review.asked(on_moved, again=False) == (
        True,
        "The merge review · it calls you",
    )
    rows = waiting.rows((on_moved,), now=NOW)
    assert briefs.entry_of(rows[-1], on_moved).merge_review == CALL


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


def gap_with_his_word() -> Record:
    """A careful task whose read on T1 names a gap a builder closes, with no gap round, and
    the owner's approval of its tip that stands."""
    gapped = replace(CALL, why="Gap: add a test", gap="add a test")
    careful = replace(OPENED["proposed"], careful=True)
    record = opened(proposed=careful, reads=(gapped,))
    landing = record.landing
    assert landing is not None
    granted = merge_approval.granted(careful, "board", MOMENT, review_seen=None)
    return replace(record, landing=replace(landing, standing=granted))


def test_his_word_beside_a_kept_gap_is_his_merges_recheck_not_the_gap() -> None:
    record = gap_with_his_word()
    assert merge_approval.stands(record).standing is not None
    on_moved = Look(record=record, basis=T2)
    assert not merging.gap_of_session(on_moved)
    assert owner_due.opened(on_moved) == owner_due.ROUND
    world = facing(base=MOVED, base_tree=MOVED_TREE)
    assert phases.due(record, world).step == "start"
    assert heads.moving(Seen(record=record, basis=T2)) != heads.GAP


def test_a_gap_kept_on_a_moved_base_is_the_sessions_with_no_word_of_his() -> None:
    record = gap_with_his_word()
    landing = record.landing
    assert landing is not None
    record = replace(record, landing=replace(landing, standing=None))
    on_moved = Look(record=record, basis=T2)
    assert merging.gap_of_session(on_moved)
    assert merging.merge_wait(on_moved) == merging.RELANDS
    found = owner_due.opened(on_moved)
    assert found.step == "gap"
    assert phases.due(record, facing(base=MOVED, base_tree=MOVED_TREE)).step == "gap"
