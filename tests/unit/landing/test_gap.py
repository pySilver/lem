"""A gap a builder can close (`model/landing/merge_gap.py`): its line under a bare call, the due
step that sends it to a builder once for each task, the owner list that gives it to the task's
session meanwhile and while that builder's span is open, the round no new round and no start over clears, the reviews counted after it,
the call and its gap carried over a clean rebase, and the two releases' forms of the records. A
gap reaches a builder only in a careful change, with no setting: in any other change its call is
the owner's."""

from datetime import timedelta
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.landing import following, frame, merge_word
from lem.app.landing import gap as gap_step
from lem.board.views.panel import review as panel_review
from lem.kernel.errors import Refusal
from lem.model.landing import (
    begin,
    carry,
    counted_read,
    green_review,
    kept_read,
    merge,
    merge_gap,
    mergeread,
    phases,
    review_cover,
    review_due,
)
from lem.model.landing.world import Due, Rules
from lem.model.owner import due as owner_due
from lem.model.owner import merge_calls, merging, waiting
from lem.model.owner.looks import Look, MergeBasis
from lem.model.task import ending, span_forms
from lem.records.journal.task import SpanMark
from lem.records.landing.propose import GapRound, MergeRead
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts, Reviewed
from lem.records.landing.start import Started
from lem.records.work import Span
from lem.store import tasks
from unit.landing.merges import (
    BY_MERGER,
    BY_OWNER,
    MOVED,
    MOVED_TREE,
    code_of,
    facing,
    opened,
)
from unit.landing.releases import LandingOf043, MergeReadOf043
from unit.landing.worlds import (
    BASE,
    CHECKED,
    MOMENT,
    OPENED,
    OTHER,
    READ,
    REVIEWED,
    SEEN,
    TIP,
    TREE,
    world,
)
from unit.owner import looked
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.records.base import Moment
    from lem.records.record import Record

AGENT = Rules(base="main", commands=("true",))
LAND_OWNER = Rules(base="main", land="owner", commands=("true",))
CAREFUL_PROPOSAL = replace(OPENED["proposed"], careful=True)
SENTENCE = "No test runs the new verb restart; add one that asserts the new pid."
GAP_REPLY = f"Verdict: call.\nGap: {SENTENCE}\n\nThe change is right.\n"
GAPPED = replace(READ, verdict="call", why=f"Gap: {SENTENCE}", gap=SENTENCE)
ROUND = GapRound(tip=TIP, gap=SENTENCE, at=MOMENT)
LATER = MOMENT + timedelta(hours=1)
UNMOVED = mergeread.Briefed(
    tip=TIP, base=BASE, base_tree=TREE, moved=False, by="claude/opus:high"
)
ON_MOVED = replace(UNMOVED, base="a" * 40, base_tree="f" * 40, moved=True)


def careful_open(**landing: object) -> Record:
    """An open careful task whose read calls the owner only to name a gap."""
    return opened(**{"proposed": CAREFUL_PROPOSAL, "reads": (GAPPED,), **landing})


# ---- the line of a gap ----


@pytest.mark.parametrize(
    ("reply", "moved", "gap"),
    [
        (GAP_REPLY, False, SENTENCE),
        (f"**Verdict: call.**\n\n**Gap:** {SENTENCE}", False, SENTENCE),
        (
            f"Verdict: call\nBase: safe. Only NOTES.md moved.\nGap: {SENTENCE}",
            True,
            SENTENCE,
        ),
        (
            f"Verdict: call.\nBase: another round, it renamed f.\nGap: {SENTENCE}",
            True,
            SENTENCE,
        ),
        (f"Verdict: call. Confirm the phone layout.\nGap: {SENTENCE}", False, None),
        (f"Verdict: merge.\nGap: {SENTENCE}", False, None),
        ("Verdict: call.\nGap:", False, None),
        ("Verdict: call.\nThe phone layout needs the owner's eye.", False, None),
        (
            f"Verdict: call.\nBase: safe. Only NOTES.md moved.\nGap: {SENTENCE}",
            False,
            None,
        ),
        (f"Verdict: call.\nGap: {SENTENCE}", True, None),
    ],
    ids=[
        "a bare call",
        "bold marks",
        "a moved base, safe",
        "a moved base, another round",
        "a call with its own sentence",
        "a merge",
        "no sentence",
        "no label",
        "the base line on a base that did not move",
        "no base line on a moved base",
    ],
)
def test_a_gap_is_the_line_after_a_bare_call_or_after_its_base_line(
    reply: str, *, moved: bool, gap: str | None
) -> None:
    assert merge_gap.gap_of(reply, moved=moved) == gap


def test_the_read_keeps_the_gap_beside_a_call_that_lem_0_4_3_reads_as_its_why() -> None:
    read = mergeread.decide(opened(), UNMOVED, GAP_REPLY, MOMENT)
    assert isinstance(read, MergeRead)
    assert (read.verdict, read.why, read.gap) == ("call", f"Gap: {SENTENCE}", SENTENCE)
    owners = mergeread.decide(
        opened(),
        UNMOVED,
        f"Verdict: call. Confirm the layout.\nGap: {SENTENCE}",
        MOMENT,
    )
    assert isinstance(owners, MergeRead)
    assert (owners.verdict, owners.why, owners.gap) == (
        "call",
        "Confirm the layout.",
        None,
    )
    moved = mergeread.decide(
        opened(),
        ON_MOVED,
        f"Verdict: call.\nBase: another round, it renamed f.\nGap: {SENTENCE}",
        MOMENT,
    )
    assert isinstance(moved, MergeRead)
    assert (moved.base_call, moved.why, moved.gap) == (
        "another round",
        "it renamed f.",
        SENTENCE,
    )


# ---- the due step and the owner list ----


def test_a_gap_in_a_careful_change_the_agent_merges_is_due_for_a_builder_once() -> None:
    record = careful_open()
    world = facing(rules=AGENT)
    due = phases.due(record, world)
    assert (due.step, due.by) == ("gap", None)
    assert SENTENCE in due.why
    told = following.following(record.task.slug, due)
    assert (told.act, told.command) == ("run", "lem land gap fix-the-login")
    used = careful_open(gap_round=ROUND)
    again = phases.due(used, world)
    assert (again.step, again.by) == ("merge", "owner")
    assert again.why == f"the owner merges it: {merge.CALLS}"


def test_the_session_waits_while_the_gaps_builder_works_and_the_owner_after_it() -> (
    None
):
    world = facing(rules=AGENT)
    working = careful_open(gap_round=ROUND)
    working = replace(working, task=replace(working.task, spans=WORKS))
    due = phases.due(working, world)
    assert (due.step, due.by) == ("wait", None)
    assert (
        'lem task span fix-the-login builder end --job "the close of a gap"' in due.why
    )
    assert following.following("fix-the-login", due).act == "wait"
    ended = replace(working, task=replace(working.task, spans=ENDED))
    after = phases.due(ended, world)
    assert (after.step, after.by) == ("merge", "owner")
    others = careful_open(gap_round=ROUND)
    other_tip = replace(
        others,
        task=replace(others.task, spans=WORKS),
        landing=replace(
            others.landing or Landing(), gap_round=replace(ROUND, tip="9" * 40)
        ),
    )
    assert phases.due(other_tip, world).by == "owner"


# The gap read of the tip on a moved base, after the read of the base before it said merge.
GAPPED_MOVED = replace(GAPPED, base=MOVED, base_tree=MOVED_TREE)
# Origin's base went back to the tree of the first base (a revert on the base).
REVERTED = facing(rules=AGENT, base="d" * 40)
REVERTED_BASIS = MergeBasis(tree=TREE, base="d" * 40, land="agent")
# Origin's base after one more move, to a third tree.
THIRD = "3" * 40
THIRD_TREE = "4" * 40
THIRD_BASIS = MergeBasis(tree=THIRD_TREE, base=THIRD, land="agent")


def owners_merge_with_no_read(record: Record, basis: MergeBasis) -> None:
    """No read covers the base of `basis`, and none is due: the merge agent merges nothing,
    "Waits for you" holds the owner's review and his merge, and no read wake is owed."""
    landing = record.landing or Landing()
    assert mergeread.latest(landing, basis.tree) is None
    seen = Look(record=record, basis=basis)
    assert merging.merge_wait(seen) == merging.OWNER
    assert not owner_due.server_merges(seen)
    rows = waiting.rows((seen,), now=looked.LATER)
    assert [row.kind for row in rows] == ["review", "merge"]


def test_a_base_that_goes_back_while_the_gaps_builder_works_selects_no_older_read() -> (
    None
):
    # The gap read on the moved base is kept when the base goes back: the older read of
    # that tree, which said merge, is not selected again, and the builder's wait stays.
    working = careful_open(reads=(READ, GAPPED_MOVED), gap_round=ROUND)
    working = replace(working, task=replace(working.task, spans=WORKS))
    assert merge.authority(working, REVERTED) == merge.CALLS
    assert mergeread.latest(working.landing or Landing(), TREE) is None
    assert counted_read.counted(working, REVERTED) == GAPPED_MOVED
    assert phases.due(working, REVERTED) == merge_gap.session_step(
        working, GAPPED_MOVED
    )
    assert phases.due(working, REVERTED).step == "wait"
    assert code_of(merge.decide(working, REVERTED, BY_MERGER, TREE)) == "merger-rule"
    seen = Look(record=working, basis=REVERTED_BASIS)
    assert merging.merge_wait(seen) == merging.RELANDS
    assert not owner_due.server_merges(seen)


def held_by_the_round() -> Record:
    """A careful task whose gap round is on its tip, whose builder works, and whose read of
    that tip on a moved base said merge after the gap read."""
    later = replace(
        READ, base=MOVED, base_tree=MOVED_TREE, base_call="safe", why="fine"
    )
    working = careful_open(reads=(GAPPED, later), gap_round=ROUND)
    return replace(working, task=replace(working.task, spans=WORKS))


def test_a_merge_read_of_the_gaps_tip_on_a_moved_base_is_his_by_the_earlier_call() -> (
    None
):
    # The gap call before the round's merge read is an earlier call: the merge is the
    # owner's for that reason first, and the round would hold it too.
    working = held_by_the_round()
    landing = working.landing or Landing()
    world = facing(rules=AGENT, base=MOVED, base_tree=MOVED_TREE)
    later = mergeread.latest(landing, MOVED_TREE)
    assert later is not None
    assert later.verdict == "merge"
    assert merge_gap.held(landing, later)
    assert merge.authority(working, world) == merge.CALLED
    assert code_of(merge.decide(working, world, BY_MERGER, TREE)) == "merger-rule"
    seen = Look(
        record=working, basis=MergeBasis(tree=MOVED_TREE, base=MOVED, land="agent")
    )
    assert merging.owner_reason(seen) == merge.CALLED
    assert merging.merge_wait(seen) == merging.OWNER


def test_a_merge_held_by_the_round_stays_the_owners_when_the_base_moves_again() -> None:
    working = held_by_the_round()
    on_moved = Look(
        record=working, basis=MergeBasis(tree=MOVED_TREE, base=MOVED, land="agent")
    )
    owners_merge_with_no_read(working, THIRD_BASIS)
    on_third = Look(record=working, basis=THIRD_BASIS)
    assert merge_calls.calling(on_third) == merge_calls.calling(on_moved)
    world = facing(rules=AGENT, base=THIRD, base_tree=THIRD_TREE)
    assert phases.due(working, world) == Due(
        step="merge", why=f"the owner merges it: {merge.CALLED}", by="owner"
    )


SECOND_GAP = replace(GAPPED_MOVED, tip=OTHER, gap="the second gap")
# Origin's base gone back to the tree of the first base, with the builder's new tip.
BACK_ON_OTHER = facing(
    rules=AGENT,
    base="d" * 40,
    tip=OTHER,
    remote=OTHER,
    local=OTHER,
    pull=replace(SEEN, head=OTHER),
)


def second_gap(*reads: MergeRead) -> Record:
    """The builder fixed the first gap on the new tip, which the checks and the review
    covered; the merge agent approved it, then a moved base brought a second gap, which calls
    the owner; `reads` come after it."""
    approved = replace(READ, tip=OTHER)
    return careful_open(
        proposed=replace(CAREFUL_PROPOSAL, tip=OTHER),
        reads=(GAPPED, approved, SECOND_GAP, *reads),
        gap_round=ROUND,
        pushed=OTHER,
        checked=replace(CHECKED, tip=OTHER),
        reviews=(replace(REVIEWED, tip=OTHER),),
    )


def test_a_second_gap_on_a_moved_base_stands_when_the_base_goes_back() -> None:
    # The second gap is the owner's: it is kept when the base goes back, and no read of the
    # tree it went back to is due.
    record = second_gap()
    owners_merge_with_no_read(record, REVERTED_BASIS)
    assert merge.authority(record, BACK_ON_OTHER) == merge.CALLS
    due = phases.due(record, BACK_ON_OTHER)
    assert (due.step, due.by) == ("merge", "owner")


def test_a_merge_read_after_a_second_gap_gives_the_merge_agent_nothing() -> None:
    # A gap call after the task's gap round is an earlier call: a later read that says
    # merge, on any base, leaves the merge the owner's.
    later = replace(READ, tip=OTHER, base="d" * 40, base_call="safe", why="fine")
    record = second_gap(later)
    assert kept_read.called(record.landing or Landing(), careful=True) == SECOND_GAP
    assert merge.authority(record, BACK_ON_OTHER) == merge.CALLED
    found = merge.decide(record, BACK_ON_OTHER, BY_MERGER, TREE)
    assert code_of(found) == "merger-rule"


def test_a_moved_base_with_its_new_read_still_merges() -> None:
    safe = replace(READ, base=MOVED, base_tree=MOVED_TREE, base_call="safe", why="docs")
    record = careful_open(reads=(READ, safe))
    world = facing(rules=AGENT, base=MOVED, base_tree=MOVED_TREE)
    assert mergeread.latest(record.landing or Landing(), MOVED_TREE) == safe
    assert merge.authority(record, world) is None
    assert merge.due(record, world).by == "merger"
    found = merge.decide(record, world, BY_MERGER, TREE)
    assert not isinstance(found, Refusal), found


def test_a_read_of_the_builders_fix_on_a_new_tip_merges_with_no_hold() -> None:
    fixed = replace(CAREFUL_PROPOSAL, tip=OTHER)
    record = careful_open(
        proposed=fixed,
        reads=(GAPPED, replace(READ, tip=OTHER)),
        gap_round=ROUND,
    )
    landing = record.landing or Landing()
    assert not merge_gap.held(landing, mergeread.latest(landing, TREE))
    assert merge.authority(record, facing(rules=AGENT, tip=OTHER)) != merge_gap.HELD


def test_a_late_careful_word_beside_a_due_gap_names_the_new_round_on_the_board_too() -> (
    None
):
    # on the standard track with the full set, so that his word leaves it green
    standard = careful_open(reviews=(replace(REVIEWED, kind="full"),))
    criteria = replace(standard.task.criteria, size="full")
    standard = replace(standard, task=replace(standard.task, criteria=criteria))
    late = replace(standard, task=replace(standard.task, owner_careful=MOMENT))
    assert phases.due(late, facing(rules=AGENT)).step == "start"
    basis = MergeBasis(tree=TREE, base=BASE, land="agent")
    assert merging.owner_reason(Look(record=late, basis=basis)) is None
    assert owner_due.due_of(Look(record=late, basis=basis)) == owner_due.ROUND
    plain = Look(record=standard, basis=basis)
    found = owner_due.due_of(plain)
    assert found is not None
    assert found.step == "gap"


def test_the_builders_commit_names_the_new_round_while_its_span_is_still_open() -> None:
    working = careful_open(gap_round=ROUND)
    working = replace(working, task=replace(working.task, spans=WORKS))
    built = phases.opened(working, facing(rules=AGENT, tip=OTHER, local=OTHER))
    assert (built.step, built.why) == (
        "start",
        "the tip moved after the proposal: a new round",
    )


START = "lem land start fix-the-login"
SPAN_END = 'lem task span fix-the-login builder end --job "the close of a gap"'
NEXT = "lem land next fix-the-login"


def in_order(said: str, *found: str) -> bool:
    """Whether each of `found` stands in `said`, each after the one before it."""
    places = [said.find(one) for one in found]
    return -1 not in places and places == sorted(places)


def ordered(said: str | None) -> None:
    """A text of the gap's wait: after a commit the new round's start comes before the span's
    end, and with no commit the span's end comes before what `lem land next` names."""
    assert said is not None
    committed, nothing = said.split("committed nothing", 1)
    assert in_order(committed, START, SPAN_END), said
    assert in_order(nothing, "end the span", NEXT), said


def test_the_wait_of_the_gaps_builder_starts_the_new_round_before_the_span_ends() -> (
    None
):
    working = careful_open(gap_round=ROUND)
    working = replace(working, task=replace(working.task, spans=WORKS))
    waits = merge_gap.session_step(working, GAPPED)
    assert waits is not None
    assert waits.step == "wait"
    ordered(waits.why)


def test_the_builders_brief_starts_the_new_round_before_the_span_ends() -> None:
    told = gap_step.told(
        "fix-the-login", gap_step.Gapped(gap_round=ROUND, review="/t/merge-review.md")
    )
    assert told is not None
    ordered(told.why)


OWN_REVIEW = "merge-review-111111111111-bbbbbbbbbbbb-1-1-1.md"


def test_the_gaps_builder_gets_the_reads_own_review_not_an_older_merge_review(
    tmp_path: Path,
) -> None:
    # the read at the tip wrote its own review file and its record, and stopped before it
    # wrote merge-review.md, which still holds the read before it
    where = workspace(tmp_path)
    named = replace(GAPPED, review=OWN_REVIEW)
    record = tasks.create(where.state, careful_open(reads=(READ, named)))
    context = frame.Context(
        ports=Mock(), workspace=where, record=record, world=facing(rules=AGENT)
    )
    (context.folder / OWN_REVIEW).write_text(GAP_REPLY)
    (context.folder / "merge-review.md").write_text("Verdict: merge. An older read.\n")
    gapped = gap_step.opened(context)
    assert gapped.review == str(context.folder / OWN_REVIEW)
    told = gap_step.told(record.task.slug, gapped)
    assert told is not None
    assert told.paths == (str(context.folder / OWN_REVIEW),)
    kept = tasks.read(where.state, record.task.slug).landing
    assert kept is not None
    assert kept.gap_round == replace(ROUND, at=context.world.now)


def test_the_gap_step_writes_the_round_and_starts_its_builders_span() -> None:
    record = merge_gap.begun(careful_open(), gap_round=replace(ROUND, at=LATER))
    assert (record.landing or Landing()).gap_round == replace(ROUND, at=LATER)
    assert record.task.spans == (
        Span(name="builder", job=span_forms.GAP_JOB, start=LATER),
    )
    marks = [one for one in record.journal if isinstance(one, SpanMark)]
    assert [(one.name, one.edge, one.job) for one in marks] == [
        ("builder", "start", span_forms.GAP_JOB)
    ]


@pytest.mark.parametrize(
    ("record", "rules", "why"),
    [
        (careful_open(), LAND_OWNER, merge.LAND_OWNER),
        (
            careful_open(reads=(replace(GAPPED, gap=None, why="Confirm the layout."),)),
            AGENT,
            merge.CALLS,
        ),
    ],
    ids=["the owner lands", "a call with no gap"],
)
def test_a_gap_goes_to_the_owner_where_more_than_the_call_makes_him_merge(
    record: Record, rules: Rules, why: str
) -> None:
    due = merge.due(record, facing(rules=rules))
    assert (due.step, due.by, due.why) == (
        "merge",
        "owner",
        f"the owner merges it: {why}",
    )


def test_a_gap_in_a_change_that_is_not_careful_goes_to_the_owner() -> None:
    record = opened(reads=(GAPPED,))
    due = merge.due(record, facing(rules=AGENT))
    assert (due.step, due.by, due.why) == (
        "merge",
        "owner",
        f"the owner merges it: {merge.CALLS}",
    )
    assert merge_gap.session_step(record, GAPPED) is None


def owner_look(
    gap_round: GapRound | None = None,
    builder: tuple[Span, ...] = (),
    *,
    marked: bool = True,
) -> Look:
    """The owner list's look at an open task whose read names a gap, careful when `marked`,
    with the gap round `gap_round` and the spans `builder` on its task."""
    proposal = replace(looked.proposed(who="merger"), careful=marked)
    named = replace(looked.read("call", why=f"Gap: {SENTENCE}"), gap=SENTENCE)
    found = looked.opened(proposed=proposal, reads=(named,), gap_round=gap_round).record
    found = replace(found, task=replace(found.task, spans=builder))
    basis = MergeBasis(tree=looked.TREE, base=looked.BASE, land="agent")
    return Look(record=found, basis=basis)


# The span of the builder of the gap round, which `lem land gap` starts.
WORKS = (Span(name="builder", job=span_forms.GAP_JOB, start=MOMENT),)
ENDED = (replace(WORKS[0], end=LATER),)
# The gap round of the read the owner list looks at, while its builder works on that tip.
LOOKED_ROUND = replace(ROUND, tip=looked.TIP)


@pytest.mark.parametrize(
    "seen",
    [owner_look(), owner_look(LOOKED_ROUND, WORKS)],
    ids=["the gap is due", "its builder works"],
)
def test_waits_for_you_shows_no_merge_while_the_gap_is_the_sessions(seen: Look) -> None:
    assert merging.gap_of_session(seen)
    assert merging.merge_wait(seen) == "relands"
    assert merge_calls.calling(seen) is None
    assert waiting.rows((seen,), now=looked.LATER) == ()


@pytest.mark.parametrize(
    "seen",
    [
        owner_look(gap_round=ROUND),
        owner_look(LOOKED_ROUND),
        owner_look(LOOKED_ROUND, ENDED),
        owner_look(marked=False),
    ],
    ids=[
        "the second gap, a read of a new tip after the round",
        "a gap round with no builder at work",
        "a builder that ended with no commit",
        "a change that is not careful",
    ],
)
def test_a_gap_that_is_not_the_sessions_shows_the_owner_his_review(
    seen: Look,
) -> None:
    assert not merging.gap_of_session(seen)
    assert merging.merge_wait(seen) == "owner"
    rows = waiting.rows((seen,), now=looked.LATER)
    assert [(row.kind, row.why) for row in rows] == [
        ("review", f"Gap: {SENTENCE}"),
        ("merge", None),
    ]


# ---- the round: no new round and no start over clears it ----


def test_no_new_round_and_no_start_over_clears_the_gap_round() -> None:
    landing = replace(careful_open(gap_round=ROUND).landing or Landing(), relands=1)
    started = Started(round=2, branch="docs/x", base_ref="main", at=LATER)
    again = begin.again(landing, started)
    assert (again.gap_round, again.relands) == (ROUND, 2)
    record = careful_open(gap_round=ROUND)
    over = ending.started_over(record, "the owner asked for it")
    assert over.landing is not None
    assert (over.landing.gap_round, over.landing.reads) == (ROUND, ())


def test_the_round_of_a_gap_keeps_the_reads_tip_its_sentence_and_the_moment() -> None:
    assert merge_gap.round_of(GAPPED, LATER) == GapRound(
        tip=TIP, gap=SENTENCE, at=LATER
    )


# ---- the reviews after the gap round ----


def reviewed(at: Moment, must_fix: int = 0) -> Reviewed:
    return replace(
        REVIEWED, kind="full", floor="full", counts=Counts(must_fix=must_fix), at=at
    )


def test_two_rounds_before_the_gap_do_not_stop_the_review_of_its_fix() -> None:
    before = (
        reviewed(MOMENT - timedelta(hours=2)),
        reviewed(MOMENT - timedelta(hours=1)),
    )
    landing = Landing(reviews=before, gap_round=ROUND)
    assert review_due.counted(landing) == ()
    assert len(review_due.rounds(landing)) == 2
    assert (
        review_cover.gone_on(landing, ("nobody reviewed what changed after it",))
        is None
    )
    used = replace(landing, gap_round=None)
    assert (
        review_cover.gone_on(used, ("nobody reviewed what changed after it",))
        is not None
    )
    after = replace(landing, reviews=(*before, reviewed(LATER), reviewed(LATER)))
    assert len(review_due.counted(after)) == 2
    assert review_cover.gone_on(after, ("the last one left 1 must-fix",)) is not None


def test_a_must_fix_after_the_gap_is_the_first_rounds_not_the_last() -> None:
    before = (
        reviewed(MOMENT - timedelta(hours=2)),
        reviewed(MOMENT - timedelta(hours=1)),
    )
    record = opened(reviews=(*before, reviewed(LATER, must_fix=1)), gap_round=ROUND)
    [first] = green_review.review(record, None)
    assert first.text == "the review left 1 must-fix"
    used = opened(reviews=(*before, reviewed(LATER, must_fix=1)))
    [last] = green_review.review(used, None)
    assert last.text == "two rounds reviewed it: the last one left 1 must-fix"
    # one must-fix, told by the review that left it; its two words hold another fact (the
    # second round), so the keys differ by their facts; with no world, the coverage is
    # unknown and gives no key
    told = green_review.identity(reviewed(LATER, must_fix=1))
    assert (first.key.kind, first.key.subject) == ("must-fix", told)
    assert (last.key.kind, last.key.subject) == ("must-fix", told)
    assert first.key.facts != last.key.facts


# ---- the call and its gap over a clean rebase ----


def test_a_gap_beside_another_round_goes_on_to_the_rebased_tip_and_is_due_there() -> (
    None
):
    before = "2" * 40
    read = replace(GAPPED, tip=before, base_call="another round", why="it renamed f.")
    carried = carry.moved(read, world(now=LATER), (read,))
    assert (carried.verdict, carried.gap, carried.carried_from, carried.tip) == (
        "call",
        SENTENCE,
        before,
        TIP,
    )
    record = careful_open(reads=(read, carried))
    assert merge.due(record, facing(rules=AGENT)).step == "gap"


# ---- the two releases ----


OLD_READ = (
    b'{"tip":"'
    + TIP.encode()
    + b'","base":"'
    + BASE.encode()
    + b'","base_tree":"'
    + TREE.encode()
    + b'","verdict":"call","why":"Gap: add a test","by":"claude/opus:high",'
    b'"at":"2026-11-25T10:00:00Z"}'
)


def test_a_landing_of_lem_0_4_3_reads_with_no_gap_and_no_gap_round() -> None:
    old = b'{"round":1,"relands":0,"phase":"open","reads":[' + OLD_READ + b"]}"
    landing = msgspec.json.decode(old, type=Landing)
    assert landing.gap_round is None
    assert (landing.reads[0].verdict, landing.reads[0].gap) == ("call", None)
    assert merge_gap.due(landing, landing.reads[0]) is None


def test_the_landing_after_a_gap_and_its_round_holds_every_key_lem_0_4_3_reads() -> (
    None
):
    read = mergeread.decide(opened(), UNMOVED, GAP_REPLY, MOMENT)
    assert isinstance(read, MergeRead)
    landing = Landing(
        phase="open", reads=(read,), gap_round=merge_gap.round_of(read, LATER)
    )
    written = msgspec.json.encode(landing)
    old = msgspec.json.decode(written, type=LandingOf043)
    assert old.phase == "open"
    assert old.reads[0].verdict == "call"
    for key in msgspec.structs.fields(MergeReadOf043):
        assert getattr(old.reads[0], key.name) == getattr(read, key.name), key.name
    keys = msgspec.json.decode(written)
    assert keys["reads"][0]["verdict"] == "call"
    assert keys["gap_round"]["gap"] == SENTENCE


# ---- the owner's word and the board while a gap is due ----


def test_the_owners_own_word_merges_the_tip_he_saw_beside_a_due_gap() -> None:
    context = cast("Context", object())
    due = Due(step="gap", why=merge_gap.NAMED)
    assert merge_word.admits(BY_OWNER, context, due)
    assert not merge_word.admits(BY_MERGER, context, due)
    assert not merge_word.admits(replace(BY_OWNER, tip=None), context, due)


def test_the_owners_own_word_merges_the_tip_he_saw_while_the_gaps_builder_works() -> (
    None
):
    working = careful_open(gap_round=ROUND)
    working = replace(working, task=replace(working.task, spans=WORKS))
    context = cast(
        "Context", SimpleNamespace(record=working, world=facing(rules=AGENT))
    )
    waits = phases.due(working, facing(rules=AGENT))
    assert waits.step == "wait"
    assert merge_word.admits(BY_OWNER, context, waits)
    assert not merge_word.admits(BY_MERGER, context, waits)
    other = cast(
        "Context",
        SimpleNamespace(
            record=careful_open(gap_round=ROUND), world=facing(rules=AGENT)
        ),
    )
    assert not merge_word.admits(BY_OWNER, other, waits)


def test_the_boards_review_card_says_a_builder_closes_the_gap() -> None:
    assert panel_review.asked(owner_look(), again=False) == (
        False,
        panel_review.GAP,
    )
    assert panel_review.asked(owner_look(LOOKED_ROUND, WORKS), again=False) == (
        False,
        panel_review.GAP,
    )
    second = owner_look(gap_round=ROUND)
    assert panel_review.asked(second, again=False) == (
        True,
        "The merge review · it calls you",
    )
