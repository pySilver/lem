"""The question of the criteria's wait and its id (`model/task/owner_question.py`), the one that
`model/owner/hold_question.py` gives the board and the task's session once it is on record, and
the one rule of an answer the task's session has not taken yet (his typed No) that the board and
the task share."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.tasks import shown_answer
from lem.board.views.panel import answered
from lem.board.views.world import Seen
from lem.model.criteria import waits
from lem.model.owner import hold_question
from lem.model.task import owner_question
from lem.records.holds import Blocked, BreakerHold, OwnerHold, Parked
from lem.records.questions import Question
from unit.board.views.small import world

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


def test_the_criteria_wait_asks_its_question_with_an_id_of_the_wait() -> None:
    hold = owner("criteria")
    asked = owner_question.current(held(hold, status="shaping"), hold)
    assert asked is not None
    assert (asked.id, asked.options) == (f"criterion:gift-note:{STAMP}", ("yes", "no"))


def test_no_question_waits_on_the_board_for_another_hold_or_none() -> None:
    for task in (
        held(None, status="building"),
        held(owner("fact"), status="shaping"),
        held(owner("plan"), status="planned"),
        held(BreakerHold(number=2, since=MOMENT), status="building"),
        held(Parked(since=MOMENT), status="building"),
        held(Blocked(why="red", fix="mend", since=MOMENT), status="landing"),
    ):
        assert hold_question.active(task) is None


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
    hold = owner("criteria")
    task = held(hold, status="shaping", questions=(old, unrelated))
    derived = owner_question.current(task, hold)
    assert derived is not None
    assert derived.id == current
    assert hold_question.active(task) is None
    task = held(hold, status="shaping", questions=(old, new, unrelated))
    assert owner_question.current(task, hold) == new
    assert hold_question.active(task) == new


def test_the_board_and_task_use_the_same_pending_answer_rule(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    found = record("gift-note", status="shaping", hold=owner("criteria"))
    seen: list[Task] = []

    def pending(task: Task) -> None:
        seen.append(task)

    monkeypatch.setattr(hold_question, "pending_answer", pending)
    assert shown_answer.pending(found) is None
    shown = Seen(record=found)
    assert answered.answered(world(shown), shown) is None
    assert seen == [found.task, found.task]
