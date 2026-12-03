"""What waits for the owner when origin's base moves under a merge that is his
(`model/owner/merging.py` `counted`, `proposed_wait`, `gap_of_session`; `merge_calls.calling`;
`calls_after_base_refusal`; `app/owner/read_order.py`; the Inbox's question; the board's read
wake, panel and brief): his row and his Inbox question stay, and no read of the merge agent is
due or woken for. The records are of today's form."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.addons.inbox import source
from lem.app.landing import reconcile
from lem.app.landing.mergeread import noted
from lem.app.owner import briefs, read_order
from lem.board.duties import merge_wakes
from lem.board.views.panel import heads
from lem.board.views.panel import review as panel_review
from lem.board.views.world import Seen
from lem.kernel.errors import Refusal
from lem.model.landing import merge, merge_approval, phases
from lem.model.landing.merge_standing import kept
from lem.model.owner import due as owner_due
from lem.model.owner import merge_calls, merging, verbs, waiting
from lem.model.owner.looks import Look, MergeBasis
from unit.landing.merges import BY_MERGER, alone, facing, opened
from unit.landing.worlds import BASE, MOMENT, OPENED, READ, TREE
from unit.owner import looked

if TYPE_CHECKING:
    from lem.addons.inbox.records import Wait
    from lem.records.record import Record

NOW = MOMENT + timedelta(hours=1)
MOVED = "a" * 40
MOVED_TREE = "f" * 40
THIRD = "3" * 40
THIRD_TREE = "4" * 40
T1 = MergeBasis(tree=TREE, base=BASE, land="agent")
T2 = MergeBasis(tree=MOVED_TREE, base=MOVED, land="agent")
T3 = MergeBasis(tree=THIRD_TREE, base=THIRD, land="agent")
CALL = replace(READ, verdict="call", why="The phone layout needs the owner's eye.")
UNUSABLE = replace(READ, verdict=None, attempts=2, why="the reply has no verdict line")
MERGE_ON_MOVED = replace(
    READ, base=MOVED, base_tree=MOVED_TREE, base_call="safe", why="Only docs moved."
)


def kinds(found: Look) -> list[tuple[str, str]]:
    """The kinds and keys of the rows that wait for the owner on the look `found`."""
    return [(row.kind, row.key) for row in waiting.rows((found,), now=NOW)]


def question(found: Look) -> Wait | None:
    """The Inbox's wait of the owner's merge row on the look `found`: its question and the
    digest of the review it asks about, which decides a withdrawal and a new question."""
    rows = [row for row in waiting.rows((found,), now=NOW) if row.kind == "merge"]
    assert len(rows) == 1
    facts = source.RowFacts(row=rows[0], look=found, claude="the-session", now=NOW)
    return source.wait_of(facts)


def stays(record: Record, before: MergeBasis, after: MergeBasis) -> None:
    """The owner's review and merge rows on the base of `before`, and the same rows, the same
    review and the same Inbox question on the moved base of `after`, with no read wake."""
    first = Look(record=record, basis=before)
    moved = Look(record=record, basis=after)
    assert merging.merge_wait(first) == merging.OWNER
    assert merging.merge_wait(moved) == merging.OWNER
    assert kinds(first) == kinds(moved)
    assert [kind for kind, _ in kinds(moved)] == ["review", "merge"]
    review = merge_calls.calling(moved)
    assert review is not None
    assert review == merge_calls.calling(first)
    asked = question(moved)
    assert asked is not None
    assert asked.asks
    assert asked.review_digest is not None
    assert asked == question(first)
    assert owner_due.due_of(moved) == owner_due.OWNER
    assert not merge_wakes.reads(record, after)


# ---- criterion 1: a read that called the owner ----


def test_a_call_keeps_his_row_and_his_inbox_question_when_the_base_moves() -> None:
    record = alone(reads=(CALL,))
    stays(record, T1, T2)
    moved = Look(record=record, basis=T2)
    assert merging.counted(moved) == CALL
    assert panel_review.asked(moved, again=False) == (
        True,
        "The merge review · it calls you",
    )
    rows = waiting.rows((moved,), now=NOW)
    assert briefs.entry_of(rows[-1], moved).merge_review == CALL


# ---- criterion 2: his word or his settings ----


def test_a_merge_he_reviews_keeps_his_row_and_question_when_the_base_moves() -> None:
    record = opened()
    record = replace(record, task=replace(record.task, owner_review=MOMENT))
    stays(record, T1, T2)


def test_a_merge_his_settings_give_him_keeps_his_row_and_question_when_the_base_moves() -> (
    None
):
    owners = replace(T1, land="owner")
    stays(opened(), owners, replace(T2, land="owner"))


def test_a_merge_of_the_merge_agents_waits_for_its_read_on_a_moved_base() -> None:
    record = opened()
    moved = Look(record=record, basis=T2)
    assert merging.merge_wait(moved) == "reads"
    assert merging.counted(moved) is None
    assert kinds(moved) == []


# ---- criterion 5: two unusable answers ----


def test_two_unusable_answers_keep_his_row_and_question_when_the_base_moves() -> None:
    stays(opened(reads=(UNUSABLE,)), T1, T2)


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
    found = phases.due(record, world)
    assert (found.step, found.by) == ("merge", "owner")


# ---- criterion 7: an earlier read that called the owner ----


def test_a_merge_read_after_a_call_leaves_his_row_on_every_base() -> None:
    record = opened(reads=(CALL, MERGE_ON_MOVED))
    landing = record.landing
    assert landing is not None
    on_moved = Look(record=record, basis=T2)
    assert merging.proposed_wait(on_moved, landing) == merging.OWNER
    review = merge_calls.calling(on_moved)
    assert review is not None
    assert review.why == merge.CALLED
    assert merge.authority(record, verdict=False) == merge.CALLED
    assert not merge_wakes.reads(record, T2)
    stays(record, T2, T3)


# ---- the owner's word beside a gap kept on a moved base ----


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
    moved = Look(record=record, basis=T2)
    assert not merging.gap_of_session(moved)
    assert owner_due.opened(moved) == owner_due.ROUND
    world = facing(base=MOVED, base_tree=MOVED_TREE)
    assert phases.due(record, world).step == "start"
    assert heads.moving(Seen(record=record, basis=T2)) != heads.GAP


def test_a_gap_kept_on_a_moved_base_is_the_sessions_with_no_word_of_his() -> None:
    record = gap_with_his_word()
    landing = record.landing
    assert landing is not None
    record = replace(record, landing=replace(landing, standing=None))
    moved = Look(record=record, basis=T2)
    assert merging.gap_of_session(moved)
    assert merging.merge_wait(moved) == merging.RELANDS
    found = owner_due.opened(moved)
    assert found.step == "gap"
    assert phases.due(record, facing(base=MOVED, base_tree=MOVED_TREE)).step == "gap"
