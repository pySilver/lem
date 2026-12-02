"""The owner's word that he reviews one task before its merge (`Task.owner_review`, written by
`lem decisions log --by owner --what "who merges the task" --chose "the owner"`): the merge is
his at each point he can say it, the one merge rule says so (`merge.authority`), and the pull
request, the owner's rows and the board say why."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.addons.inbox import body
from lem.addons.inbox.source import RowFacts
from lem.app.landing import merge_notes, pr_head
from lem.app.owner import forge
from lem.board.duties import merge as merge_duty
from lem.board.views import where
from lem.board.views.timeline import moves
from lem.model.decisions import log, marks
from lem.model.landing import (
    behind_kept,
    careful_words,
    front_kept,
    merge,
    merge_approval,
    merge_approval_keys,
    merge_call,
    merge_standing,
    proposal_carry,
    propose,
)
from lem.model.owner import merging, waiting
from lem.model.owner.looks import Look, MergeBasis
from lem.model.task import part_record
from lem.model.task.parts import Part
from lem.records.decisions import Taken
from lem.records.landing.merge import MergeAccepted, MergeIntent
from lem.records.record import Record
from lem.records.task import Shape
from unit.landing.merges import BY_MERGER, BY_OWNER, code_of, facing, opened
from unit.landing.proposals import full, with_landing
from unit.landing.test_approval_acts import BASE_MOVED, FRONT
from unit.landing.test_careful_merger import AGENT, careful_open
from unit.landing.test_propose import text_of
from unit.landing.worlds import MOMENT, OTHER, READ, REVIEWED, TIP, TREE, world
from unit.owner import looked

if TYPE_CHECKING:
    from lem.records.base import Moment

LATER = MOMENT + timedelta(minutes=5)
REVIEW = log.Logged(
    by="owner",
    what=marks.REVIEW,
    chose=marks.REVIEWER,
    why="let me merge this one",
)


def reviewed(record: Record, at: object = MOMENT) -> Record:
    """`record` with his word that he reviews it, said at `at`."""
    return replace(record, task=replace(record.task, owner_review=at))


def approved(record: Record) -> Record:
    """`record` with his approval of its proposal, given at `MOMENT`."""
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    granted = merge_approval.granted(
        landing.proposed, "board", MOMENT, review_seen=None
    )
    return replace(record, landing=replace(landing, standing=granted))


# ---- the writer ----


def test_his_word_written_by_the_decisions_log_marks_the_task_at_its_newest_moment() -> (
    None
):
    first = log.logged(opened(), asked=REVIEW, now=MOMENT)
    assert first.task.owner_review == MOMENT
    taken = first.task.decisions[-1]
    assert isinstance(taken, Taken)
    assert (taken.what, taken.chose) == ("who merges the task", "the owner")
    again = log.logged(first, asked=REVIEW, now=LATER)
    assert again.task.owner_review == LATER
    # careful stays apart: the word marks no careful, and careful keeps its first moment
    assert again.task.owner_careful is None


@pytest.mark.parametrize(
    "asked",
    [
        replace(REVIEW, by="lead"),
        replace(REVIEW, by="lem"),
        replace(REVIEW, chose="the merge agent"),
        replace(REVIEW, what="who builds the task"),
    ],
    ids=["the lead", "lem", "another pick", "another question"],
)
def test_no_other_decision_sets_the_mark_and_none_clears_it(asked: log.Logged) -> None:
    assert log.logged(opened(), asked=asked, now=MOMENT).task.owner_review is None
    marked = reviewed(opened())
    assert log.logged(marked, asked=asked, now=LATER).task.owner_review == MOMENT


def test_a_part_of_a_feature_he_reviews_takes_his_word() -> None:
    feature = reviewed(full()).task
    part = Part(slug="part-one", ask="the first part", heading="The first part")
    made = part_record.part_task(feature, part, feature.criteria, LATER)
    assert made.owner_review == MOMENT


# ---- the merge rule at each point he can say it ----


def test_said_before_the_proposal_the_proposal_names_him_and_the_text_says_why() -> (
    None
):
    green = with_landing(full(), reviews=(replace(REVIEWED, kind="full"),))
    plain = propose.made(green, world(rules=AGENT), ())
    assert (plain.green, plain.who_acts) == (True, "merger")
    made = propose.made(reviewed(green), world(rules=AGENT), ())
    assert (made.green, made.who_acts) == (True, "owner")
    out = text_of(reviewed(green), rules=AGENT).splitlines()
    assert out[0] == pr_head.GREEN
    assert pr_head.REVIEWS in out
    assert pr_head.REVIEWS not in text_of(green, rules=AGENT).splitlines()


def test_a_careful_change_he_reviews_says_careful_and_his_word_not_the_settings() -> (
    None
):
    called = replace(REVIEWED, careful=True, careful_why="it charges.", kind="full")
    money = Shape(type="feat", why="w", track="full", careful=("money",))
    record = reviewed(with_landing(full(shape=money), reviews=(called,)))
    out = text_of(record, rules=AGENT).splitlines()
    shown = [line for line in out if line.startswith("**Careful**")]
    assert len(shown) == 1
    assert "so the owner merges it" not in shown[0]
    assert "The merge agent may merge it" not in shown[0]
    assert out[out.index(shown[0]) + 1] == pr_head.REVIEWS


def test_said_after_the_proposal_the_merge_agent_may_not_merge_and_the_owner_may() -> (
    None
):
    record = opened()
    world_now = facing(rules=AGENT)
    assert merge.authority(record, world_now) is None
    assert isinstance(
        merge.decide(record, world_now, BY_MERGER, TREE), merge_call.Merging
    )
    said = reviewed(record)
    assert merge.authority(said, world_now) == merge.REVIEWS
    assert code_of(merge.decide(said, world_now, BY_MERGER, TREE)) == "merger-rule"
    assert isinstance(merge.decide(said, world_now, BY_OWNER, TREE), merge_call.Merging)
    due = merge.due(said, world_now)
    assert (due.by, due.why) == ("owner", f"the owner merges it: {merge.REVIEWS}")


def test_said_after_a_careful_change_the_settings_let_the_agent_merge_no_gap_is_his() -> (
    None
):
    gap = replace(READ, verdict="call", gap="the test of criterion 2 is missing")
    record = careful_open(reads=(gap,))
    world_now = facing(rules=AGENT)
    assert merge.due(record, world_now).step == "gap"
    said = reviewed(record)
    assert merge.due(said, world_now).by == "owner"


def look_of(record: Record) -> Look:
    """The board's look at the task, with the settings `land = "agent"` and careful agent."""
    basis = MergeBasis(
        tree=looked.TREE, base=looked.BASE, land="agent", careful="agent"
    )
    return Look(record=record, basis=basis)


def read_merge() -> Record:
    """An open task, green, whose merge agent's read said merge, as the board sees it."""
    found = looked.opened(proposed=looked.proposed(), reads=(looked.read("merge"),))
    return found.record


def test_said_after_a_read_that_said_merge_the_server_merges_nothing_and_he_is_called() -> (
    None
):
    record = read_merge()
    assert merging.merge_wait(look_of(record)) == merging.MERGES
    said = reviewed(record, looked.LATER)
    seen = look_of(said)
    assert merging.merge_wait(seen) == merging.OWNER
    assert merging.owner_reason(seen) == merge.REVIEWS
    assert merge_duty.merger_of(said, forge.Look(), frozenset()) is None
    rows = waiting.rows((seen,), now=looked.LATER)
    assert [(row.kind, row.why) for row in rows] == [
        ("review", merge.REVIEWS),
        ("merge", merge.REVIEWS),
    ]
    assert where.merge(said, rows[0]).endswith(
        "The owner said he reviews this one before the merge."
    )


def approved_seeing(record: Record, at: Moment) -> Record:
    """`record` with his approval of its proposal given at `at`, through the one writer, which
    reads the mark the task holds then."""
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    granted = merge_approval.granted(
        landing.proposed, "board", at, review_seen=record.task.owner_review
    )
    return replace(record, landing=replace(landing, standing=granted))


def test_a_word_after_his_approval_holds_it_his_approval_after_it_stands_and_again_holds() -> (
    None
):
    record = approved(opened())
    assert merge_approval.stands(record).standing is not None
    said = log.logged(record, asked=REVIEW, now=LATER)
    answer = merge_approval.stands(said)
    assert answer.approval is not None
    assert answer.why == merge_approval_keys.REVIEWS
    assert merge.due(said, facing()).standing is False
    assert merge_duty.merger_of(said, forge.Look(), frozenset()) is None
    # his approval after his word saw the word, and stands
    again = approved_seeing(said, LATER)
    assert merge_approval.stands(again).standing is not None
    # the same word logged once more after that approval holds it again
    twice = log.logged(again, asked=REVIEW, now=LATER)
    assert twice.task.owner_review == LATER
    assert merge_approval.stands(twice).why is None
    thrice = log.logged(again, asked=REVIEW, now=LATER + timedelta(seconds=1))
    assert merge_approval.stands(thrice).why == merge_approval_keys.REVIEWS


def test_an_approval_and_a_word_in_the_same_second_are_told_apart_by_what_it_saw() -> (
    None
):
    before = approved_seeing(opened(), MOMENT)
    after = reviewed(before, MOMENT)
    assert merge_approval.stands(after).why == merge_approval_keys.REVIEWS
    seen = approved_seeing(reviewed(opened(), MOMENT), MOMENT)
    assert merge_approval.stands(seen).standing is not None


def test_his_word_kept_behind_the_front_and_for_a_head_behind_keeps_the_mark_it_saw() -> (
    None
):
    said = reviewed(opened())
    front = front_kept.kept(said, FRONT, BY_OWNER, LATER)
    assert front is not None and front.standing is not None
    assert front.standing.review_seen == MOMENT
    behind = behind_kept.behind(said, BY_OWNER, LATER)
    assert behind.standing is not None
    assert behind.standing.review_seen == MOMENT


def test_his_word_refused_for_a_moved_base_keeps_the_mark_it_saw_and_its_carry_too() -> (
    None
):
    said = reviewed(opened())
    kept = merge_standing.kept(said, BASE_MOVED, BY_OWNER, LATER)
    assert kept is not None
    _, standing = kept
    assert standing is not None and standing.review_seen == MOMENT
    landing = said.landing
    assert landing is not None and landing.proposed is not None
    held = replace(landing, standing=standing)
    made = replace(landing.proposed, tip=OTHER)
    moved = merge_approval.moved(held, made, carried=True)
    assert moved is not None and moved.tip == OTHER
    assert moved.review_seen == MOMENT


# ---- what the owner reads: the command's line, GitHub's text, his Inbox ----


def test_the_command_says_the_merge_is_his_or_that_a_merge_call_is_on_its_way() -> None:
    said = log.logged(opened(), asked=REVIEW, now=MOMENT)
    taken = said.task.decisions[-1]
    assert isinstance(taken, Taken)
    slug = said.task.slug
    assert marks.said(said, taken) == marks.YOURS.format(slug=slug)
    intent = MergeIntent(tip=TIP, by="merger", via="server", at=MOMENT)
    queued = MergeAccepted(tip=TIP, at=MOMENT, queued="merge queue", by="merger")
    for calling in (intent, queued):
        field = "intent" if calling is intent else "accepted"
        found = with_landing(said, **{field: calling})
        assert marks.said(found, taken) == marks.ON_ITS_WAY.format(slug=slug)
    other = log.logged(opened(), asked=replace(REVIEW, by="lead"), now=MOMENT)
    other_taken = other.task.decisions[-1]
    assert isinstance(other_taken, Taken)
    assert marks.said(other, other_taken) is None


AGENT_LINE = f"**Careful**: the review says so: it charges. {pr_head.AGENT_MERGES}"
BODY = f"**Green.** It is green.\n\n{AGENT_LINE}\n\n## Checks\n\n- the checks passed\n"


def test_a_late_word_reaches_the_pull_request_at_the_merge_review() -> None:
    record = opened()
    assert merge_notes.body_of(BODY, record, None) is None
    said = reviewed(record)
    body = merge_notes.body_of(BODY, said, None)
    assert body is not None
    lines = body.splitlines()
    assert AGENT_LINE not in lines
    assert "**Careful**: the review says so: it charges." in lines
    assert pr_head.REVIEWS in lines
    assert merge_notes.body_of(body, said, None) == body
    assert pr_head.REVIEWS in merge_notes.wanted(said, None)


def test_the_proposals_view_of_his_approval_holds_it_for_his_word_as_the_rule_does() -> (
    None
):
    record = approved(opened())
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    made = landing.proposed
    plain, _ = proposal_carry.judged(record, facing(), made)
    said = reviewed(record, LATER)
    held, _ = proposal_carry.judged(said, facing(), made)
    assert held.owner_merge is not None
    assert held.owner_merge.state == "ended"
    assert held.owner_merge.why == merge_approval_keys.REVIEWS
    assert (
        plain.owner_merge is None
        or plain.owner_merge.why != merge_approval_keys.REVIEWS
    )


def test_his_inbox_question_names_his_word_beside_the_merge_agents_call() -> None:
    found = looked.opened(proposed=looked.proposed(), reads=(looked.read("call"),))
    said = reviewed(found.record, looked.LATER)
    seen = look_of(said)
    rows = waiting.rows((seen,), now=looked.LATER)
    merge_row = next(row for row in rows if row.kind == "merge")
    facts = RowFacts(row=merge_row, look=seen, claude=None, now=looked.LATER)
    text = body.merge_said(facts)
    assert text.startswith("The merge agent calls the owner. Verdict: call.")
    assert f"The merge is the owner's: {merge.REVIEWS}." in text


# ---- the board, the task list and the records ----


def test_the_timeline_says_the_merge_waits_for_him_after_his_late_word() -> None:
    record = opened()
    assert moves.waits_for_merge(record)[1] == "The merge agent reads it"
    assert moves.waits_for_merge(reviewed(record))[1] == "It waits for your merge"


def test_a_record_of_lem_0_4_14_with_no_key_reads_as_before_and_keeps_every_key() -> (
    None
):
    old = msgspec.json.encode(opened())
    assert b"owner_review" not in old
    read = msgspec.json.decode(old, type=Record)
    assert read.task.owner_review is None
    assert merge.authority(read, facing()) is None
    written = msgspec.json.decode(msgspec.json.encode(reviewed(read)))
    before = msgspec.json.decode(old)
    assert written["task"] == {**before["task"], "owner_review": "2026-11-25T10:00:00Z"}


def test_the_word_takes_no_new_landing_and_no_careful_review() -> None:
    record = opened(reviews=(replace(REVIEWED, kind="full"),))
    said = log.logged(record, asked=REVIEW, now=MOMENT)
    assert said.landing == record.landing
    assert said.task.owner_careful is None
    assert not careful_words.after_proposal(said)
    assert merge.due(said, facing()).step == "merge"
