"""The owner's "go alone", "go alone, plan only" and "with me" on one task: the questions that
wait take their picks, the merge is his, and a word changes nothing after the merge went its way
(criteria 1, 3, 5 and 6 of `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1)."""

import dataclasses
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.asks import checked, recorded, send
from lem.app.decisions.writing import updated
from lem.app.sessions import opening
from lem.app.tasks import alone, listing
from lem.app.tasks.alone_reach import Reach
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import made
from lem.model.decisions import log, marks
from lem.model.landing import merge
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.decisions import Taken
from lem.records.landing.merge import MergeIntent
from lem.records.landing.record import Landing
from lem.records.task import Shape
from lem.records.work import Plan
from lem.store import places, tasks
from unit.asks import world as asks
from unit.landing.worlds import MERGED, TIP
from unit.owner import alone_world
from unit.owner.alone_world import LATER, MORNING, SLUG, World

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

FORM = "Which export form?"
CELL = "Keep an empty cell for a missing note?"
NAME = "What does the file name say?"
ALONE_LINE = "No longer asked: you said go alone"


@pytest.fixture
def world(tmp_path: Path) -> World:
    """Criterion 1's task in its interview, a talk: its ask waits in the session."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout)
    return found


@pytest.fixture
def inbox_world(tmp_path: Path) -> World:
    """A task whose wait is no talk (one more fact of the owner's), with its ask in the owner's
    Inbox."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.inbox_task(found.checkout)
    return found


def takens(record: Record) -> list[Taken]:
    return [one for one in record.task.decisions if isinstance(one, Taken)]


def withdrawals(world: World) -> list[tuple[str, tuple[str, ...]]]:
    return [
        (message.body, message.supersedes)
        for _, message in world.inbox.messages
        if message.supersedes
    ]


def test_go_alone_takes_the_waiting_question_with_its_recommended_option_and_his_answer_first(
    inbox_world: World,
) -> None:
    inbox_world.put()
    ask = inbox_world.read().task.asks[0].id
    inbox_world.inbox.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("B",))}, "Answered 1 question."
    )
    said = inbox_world.said("alone")
    (went,) = said.tasks
    assert went.changed
    assert went.answers == (f"{FORM} B",)
    assert [(one.question, one.chose) for one in went.picks] == [
        (f"{ask}/2", "Yes"),
        (f"{ask}/3", None),
    ]
    assert withdrawals(inbox_world) == [(ALONE_LINE, ("msg_1/q-2", "msg_1/q-3"))]
    assert inbox_world.inbox.states["msg_1/q-2"] == "superseded"
    record = inbox_world.read()
    task = record.task
    assert (task.mode, task.mode_since, task.owner_review) == (
        "alone",
        MORNING,
        MORNING,
    )
    questions = task.asks[0].questions
    assert [(one.state, one.went_alone) for one in questions] == [
        ("answered", False),
        ("withdrawn", True),
        ("withdrawn", True),
    ]
    assert questions[0].answer is not None and questions[0].answer.words == "B"
    mark, cell = takens(record)
    assert (mark.what, mark.chose, mark.by, mark.why) == (
        marks.REVIEW,
        marks.REVIEWER,
        "owner",
        "go alone",
    )
    assert (cell.what, cell.chose, cell.by) == (CELL, "Yes", "lem")
    assert cell.why == f"the task goes alone: ask {ask}, question 2"
    assert went.picks[0].decision == cell.id
    assert task.asks[0].due == ()


def test_his_own_words_under_other_stay_his_answer_and_take_no_pick(
    inbox_world: World,
) -> None:
    inbox_world.put()
    ask = inbox_world.read().task.asks[0].id
    words = "Only for a note older than a day"
    inbox_world.inbox.owner_answers(
        "msg_1", {"msg_1/q-2": ThreadAnswer(other=words)}, "Answered 1 question."
    )
    (went,) = inbox_world.said("alone").tasks
    (unread,) = went.unread
    assert words in unread
    assert f"--question {ask}/2" in unread
    assert [one.question for one in went.picks] == [f"{ask}/1", f"{ask}/3"]
    assert withdrawals(inbox_world) == [(ALONE_LINE, ("msg_1/q-1", "msg_1/q-3"))]
    record = inbox_world.read()
    questions = record.task.asks[0].questions
    assert [(one.state, one.went_alone) for one in questions] == [
        ("withdrawn", True),
        ("open", False),
        ("withdrawn", True),
    ]
    assert CELL not in [one.what for one in takens(record)]


def test_a_task_that_went_alone_is_the_owners_to_merge(world: World) -> None:
    assert merge.authority(world.read(), verdict=False) != merge.REVIEWS
    world.said("alone")
    assert merge.authority(world.read(), verdict=False) == merge.REVIEWS


def test_a_question_in_words_waits_for_the_sessions_guess_until_a_decision_names_it(
    world: World,
) -> None:
    world.put()
    world.said("alone")
    ask = world.read().task.asks[0].id
    shown = listing.shown(world.checkout, SLUG)
    assert (shown.alone, shown.alone_by) == (True, "word")
    assert shown.guesses_due == (f"{ask}/3",)
    guess = log.Logged(
        what=NAME,
        chose="notes-in-order.csv",
        why=f"the task goes alone: ask {ask}, question 3",
        by="lem",
    )
    state = world.checkout / places.STATE
    updated(state, SLUG, lambda record: log.logged(record, asked=guess, now=LATER))
    assert listing.shown(world.checkout, SLUG).guesses_due == ()


def test_go_alone_after_the_merge_call_went_to_github_is_refused_and_writes_nothing(
    world: World,
) -> None:
    world.put()
    intent = MergeIntent(tip=TIP, by="merger", via="server", at=MORNING)
    state = world.checkout / places.STATE
    for landing in (Landing(intent=intent), Landing(merged=MERGED)):
        updated(
            state, SLUG, lambda record, found=landing: replace(record, landing=found)
        )
        before = world.read()
        with pytest.raises(Refusal) as refused:
            world.said("alone", at=LATER)
        assert "go alone changes nothing" in refused.value.why
        after = world.read()
        assert after.task == before.task
        assert withdrawals(world) == []
    assert refused.value.code == "merged"


def test_plan_only_stops_at_the_plan_and_on_the_fast_track_works_as_go_alone(
    world: World,
) -> None:
    said = world.said("alone", plan_only=True)
    assert (said.plan_taken, world.read().task.plan_only) == (False, True)
    assert alone.line(SLUG, said).startswith(f"{SLUG} goes alone")
    fast = Shape(type="feat", why="one line", track="small")
    asks.task(world.checkout, slug="small-one", shape=fast)
    small = world.said("alone", slug="small-one", plan_only=True)
    assert small.plan_taken
    assert not world.read("small-one").task.plan_only
    assert "works as go alone" in alone.line("small-one", small)
    plan = Plan(path="docs/plans/2026-12-05-planned.md")
    asks.task(world.checkout, slug="planned", plan=plan)
    assert world.said("alone", slug="planned", plan_only=True).plan_taken


class ShowingGit(ModelGit):
    """A repository whose task branch holds the task's plan, committed before the record says
    so."""

    def show(self, where: Path, rev: str, path: str) -> bytes | None:
        if rev == "feat/branch-plan" and path.endswith("-branch-plan.md"):
            return b"# The plan\n"
        return None


def test_plan_only_on_a_task_whose_branch_holds_its_plan_works_as_go_alone(
    tmp_path: Path,
) -> None:
    found = alone_world.world_of(tmp_path / "shop")
    git = ShowingGit(checkout=found.checkout)
    ports = fake_ports(git, LocalForge(remote=git), found.terminal)
    here = dataclasses.replace(found.reach.here, ports=ports)
    reach = Reach(here=here, inbox=found.reach.inbox)
    asks.task(found.checkout, slug="branch-plan", branch="feat/branch-plan")
    word = alone_world.Word(said="alone", at=MORNING, plan_only=True)
    assert alone.said(reach, "branch-plan", word).plan_taken
    asks.task(found.checkout, slug="no-plan", branch="feat/no-plan")
    other = alone_world.Word(said="alone", at=MORNING, plan_only=True)
    assert not alone.said(reach, "no-plan", other).plan_taken


def test_with_me_brings_the_task_back_and_keeps_the_picks_and_the_merge_his(
    world: World,
) -> None:
    world.put()
    world.said("alone")
    picked = len(world.read().task.decisions)
    back = world.said("with-me", at=LATER)
    assert alone.line(SLUG, back).startswith(f"{SLUG} asks the owner again")
    task = world.read().task
    assert (task.mode, task.mode_since, task.owner_review) == (
        "with-owner",
        LATER,
        MORNING,
    )
    assert len(task.decisions) == picked
    assert merge.authority(world.read(), verdict=False) == merge.REVIEWS
    shown = listing.shown(world.checkout, SLUG)
    assert (shown.alone, shown.alone_by) == (False, None)


def test_a_word_older_than_the_one_on_record_changes_nothing(world: World) -> None:
    world.said("with-me", at=LATER)
    said = world.said("alone", at=LATER - timedelta(minutes=5))
    assert not said.tasks[0].changed
    assert world.read().task.mode == "with-owner"
    assert world.read().task.owner_review is None
    assert "changes nothing" in alone.line(SLUG, said)


def test_go_alone_on_a_feature_reaches_each_part_that_did_not_land(
    world: World,
) -> None:
    asks.task(world.checkout, slug="feature", after=("part-one", "part-two"))
    asks.task(world.checkout, slug="part-one", part_of="feature")
    asks.task(world.checkout, slug="part-two", part_of="feature", status="landed")
    said = world.said("alone", slug="feature")
    assert [one.task for one in said.tasks] == ["feature", "part-one"]
    assert world.read("part-one").task.mode == "alone"
    assert world.read("part-two").task.mode == "with-owner"


def test_a_word_said_outside_the_tasks_live_session_wakes_it(world: World) -> None:
    opening.open_session(world.reach.here, SLUG, "new", None, MORNING)
    said = world.said("alone")
    assert said.tasks[0].woke
    assert ("session-1", f"lem: {SLUG} owner") in world.terminal.told
    inside = dataclasses.replace(world.reach.here, caller="session-1")
    word = alone_world.Word(said="with-me", at=LATER)
    told = len(world.terminal.told)
    assert (
        not alone.said(Reach(here=inside, inbox=world.inbox), SLUG, word).tasks[0].woke
    )
    assert len(world.terminal.told) == told


def test_a_word_during_the_send_of_an_ask_withdraws_it_once_its_receipt_is_written(
    inbox_world: World,
) -> None:
    path = asks.ask_file(inbox_world.checkout.parent / "session", alone_world.INTERVIEW)
    asked = recorded.Asked(path=path, replaces=None, claude=asks.SESSION)
    state = inbox_world.checkout / places.STATE
    ask = recorded.written(state, SLUG, asked, checked.text_of(path)).ask
    inbox_world.said("alone")
    held = inbox_world.read().task.asks[0]
    assert held.receipt is None
    assert held.held_withdrawal is not None
    assert held.due == ()
    sender = made.sender_of(asks.SESSION)
    sent = send.sent(inbox_world.inbox, (state, SLUG), ask, sender, clock.now())
    assert withdrawals(inbox_world) == [
        (ALONE_LINE, ("msg_1/q-1", "msg_1/q-2", "msg_1/q-3"))
    ]
    assert sent.due == ()
    assert sent.held_withdrawal is None
    assert set(inbox_world.inbox.states.values()) == {"superseded"}


def test_a_task_that_ended_takes_no_word(world: World) -> None:
    state = world.checkout / places.STATE
    tasks.update(
        state,
        SLUG,
        lambda record: replace(record, task=replace(record.task, status="dropped")),
        world.read().revision,
    )
    with pytest.raises(Refusal) as refused:
        world.said("alone")
    assert refused.value.code == "ended"
