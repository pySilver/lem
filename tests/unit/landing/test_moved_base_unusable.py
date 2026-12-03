"""A merge that two unusable replies of the merge agent gave to the owner stays his when
origin's base moves, as a read that says `call` does: `lem land next` names his merge, and his
rows and his Inbox question stay, also after Lem refused a merge for a moved base. Two unusable
replies on a moved base say another round, and a new round answers them. The records are of
today's form, and the cases name only what the app had before the kept read."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import reconcile
from lem.app.landing.mergeread import noted
from lem.app.owner import read_order
from lem.kernel.errors import Refusal
from lem.model.landing import merge, mergeread, phases
from lem.model.landing.merge_standing import kept
from lem.model.owner import verbs, waiting
from lem.model.owner.looks import Look, MergeBasis
from unit.landing.merges import BY_MERGER, MOVED, MOVED_TREE, facing, moved, opened
from unit.landing.moved_owner import (
    NOW,
    T1,
    T2,
    THIRD,
    THIRD_TREE,
    UNUSABLE,
    kinds,
    owners_merge,
    stays,
    stays_his,
)
from unit.landing.worlds import MOMENT, OPENED
from unit.owner import looked

if TYPE_CHECKING:
    from lem.records.record import Record


def test_two_unusable_answers_stay_his_when_the_base_moves() -> None:
    record = opened(reads=(UNUSABLE,))
    assert mergeread.settled(UNUSABLE)
    stays_his(record, facing(), moved())
    assert phases.due(record, moved()).why == f"the owner merges it: {merge.CALLS}"


def test_two_unusable_answers_keep_his_row_and_question_when_the_base_moves() -> None:
    stays(opened(reads=(UNUSABLE,)), T1, T2)


def test_two_unusable_answers_on_a_moved_base_say_another_round_and_are_not_kept() -> (
    None
):
    another = replace(
        UNUSABLE, base=MOVED, base_tree=MOVED_TREE, base_call=mergeread.ROUND
    )
    record = opened(reads=(another,))
    assert phases.due(record, facing(base=THIRD, base_tree=THIRD_TREE)).step == "start"


def test_two_unusable_answers_on_a_moved_base_answered_by_a_run_take_a_fresh_read() -> (
    None
):
    another = replace(
        UNUSABLE, base=MOVED, base_tree=MOVED_TREE, base_call=mergeread.ROUND
    )
    checked = replace(OPENED["checked"], base=MOVED, base_tree=MOVED_TREE)
    record = opened(reads=(another,), checked=checked)
    third = facing(base=THIRD, base_tree=THIRD_TREE)
    assert phases.due(record, third).step == "merge-review"


def refused_then_unread() -> Record:
    """An open task whose merge Lem refused for a moved base, then whose merge agent answered
    twice with nothing Lem could record, each with its note in the journal."""
    record = looked.opened(proposed=looked.proposed()).record
    base_moved = Refusal("base", "the base moved", "read the moved base")
    held = kept(record, base_moved, BY_MERGER, MOMENT)
    assert held is not None
    record = reconcile.stood(record, held=held)
    review = replace(looked.read(None), attempts=2, at=MOMENT)
    return noted(record, read=review)


def test_a_call_with_no_verdict_after_a_base_refusal_stays_his_on_a_newer_base() -> (
    None
):
    # The base moved once more after Lem's refusal for the base and the read that came
    # after it: the read with no verdict is kept, and the merge stays his.
    record = refused_then_unread()
    newer = MergeBasis(tree="d" * 40, base="9" * 40, land="agent")
    after = read_order.after_refusal(record, newer.tree)
    assert after is True
    seen = Look(record=record, basis=newer, read_after_refusal=after)
    assert kinds(seen) == [
        ("review", "review:gift-note"),
        ("merge", "merge:gift-note"),
    ]
    rows = waiting.rows((seen,), now=NOW)
    landing = record.landing
    assert landing is not None
    assert verbs.verb(rows[-1], record.task, landing) == "Merge the pull request #44"
    world = facing(
        tip=looked.TIP,
        remote=looked.TIP,
        local=looked.TIP,
        base=newer.base,
        base_tree=newer.tree,
    )
    assert owners_merge(phases.due(record, world))
