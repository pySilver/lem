"""The question each wait of the owner asks and its id (`model/owner/hold_question.py`), which
the board's rows, the Inbox and the task's session read, and the one rule of an answer the task's
session has not taken yet that the board and the task share."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.tasks import shown_answer
from lem.board.views.panel import held_head
from lem.model.criteria import waits
from lem.model.owner import hold_question
from lem.records.holds import Blocked, BreakerHold, OwnerHold, Parked
from lem.records.questions import Question

if TYPE_CHECKING:
    import pytest

    from lem.records.holds import Hold, OwnerWait
    from lem.records.task import Task

STAMP = "20261125T100000Z"


def held(hold: Hold | None, **fields: object) -> Task:
    """A task of `fields` under `hold`."""
    return record("gift-note", hold=hold, **fields).task


def owner(on: OwnerWait) -> OwnerHold:
    return OwnerHold(on=on, line="waits for the owner", since=MOMENT)


def test_each_wait_the_board_answers_asks_its_question_with_an_id_of_the_wait() -> None:
    found = {
        "breaker": held(BreakerHold(number=2, since=MOMENT), status="building"),
        "plan": held(owner("plan"), status="planned"),
        "skip": held(owner("skip-read"), status="shaping"),
        "criterion": held(owner("criteria"), status="shaping"),
    }
    asked = {topic: hold_question.standing(task) for topic, task in found.items()}
    assert {topic: one.id for topic, one in asked.items() if one} == {
        "breaker": f"breaker:gift-note:2:{STAMP}",
        "plan": f"plan:gift-note:{STAMP}",
        "skip": f"skip:gift-note:{STAMP}",
        "criterion": f"criterion:gift-note:{STAMP}",
    }
    options = {topic: one.options for topic, one in asked.items() if one}
    assert options == {
        "breaker": ("help", "park", "drop"),
        "plan": ("build", "drop"),
        "skip": ("yes", "no"),
        "criterion": ("yes", "no"),
    }
    breaker = asked["breaker"]
    assert breaker is not None
    assert breaker.question == "Breaker 2 of gift-note: help, park or drop the task?"


def test_no_question_waits_on_the_board_for_another_hold_or_none() -> None:
    for task in (
        held(None, status="building"),
        held(owner("fact"), status="shaping"),
        held(owner("plan"), status="building"),
        held(Parked(since=MOMENT), status="building"),
        held(Blocked(why="red", fix="mend", since=MOMENT), status="landing"),
    ):
        assert hold_question.standing(task) is None


def test_the_question_with_the_current_hold_key_waits() -> None:
    old = Question(
        id="criterion:gift-note:20261125T090000Z",
        topic="criterion",
        question=waits.QUESTION,
        options=("yes", "no"),
        asked=MOMENT - timedelta(hours=1),
    )
    current = f"criterion:gift-note:{STAMP}"
    new = replace(old, id=f"{current}-2", asked=MOMENT, digest="d" * 16)
    unrelated = replace(new, id=f"criterion:other-task:{STAMP}")
    task = held(owner("criteria"), status="shaping", questions=(old, unrelated))
    derived = hold_question.standing(task)
    assert derived is not None
    assert derived.id == current
    task = held(owner("criteria"), status="shaping", questions=(old, new, unrelated))
    assert hold_question.standing(task) == new


def test_the_board_and_task_use_the_same_pending_answer_rule(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    found = record(
        "gift-note", status="building", hold=BreakerHold(number=1, since=MOMENT)
    )
    seen: list[Task] = []

    def pending(task: Task) -> None:
        seen.append(task)

    monkeypatch.setattr(hold_question, "pending_answer", pending)
    assert shown_answer.pending(found) is None
    assert (
        held_head.breaker(found.task, working=False)
        == "The build stopped: its breaker waits for you"
    )
    assert seen == [found.task, found.task]
