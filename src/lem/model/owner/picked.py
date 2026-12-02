"""The record of a pick by time (`pick.py`): the card's answer, which names the pick's decision,
and the decision by `lem` with the minutes the card waited; the line that says it; and the
name of its event's document, which the task's session writes in the task's folder.

A pick is a decision of the shared row of numbers, so its document `event-N.md` is named by it.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.decisions import book
from lem.model.owner.pick import MINUTE, minutes
from lem.records.base import Frozen, Moment
from lem.records.decisions import Taken
from lem.records.questions import Answer

if TYPE_CHECKING:
    from lem.records.questions import Question
    from lem.records.record import Record
    from lem.records.task import Task

STAMP = "%Y-%m-%d %H:%M UTC"


class Chosen(Frozen, frozen=True, kw_only=True):
    """The card's recommended option as the pick takes it: its label and why, the labels of
    every option, and the moment its answer is kept under."""

    label: str
    why: str
    options: tuple[str, ...]
    at: Moment


def taken(record: Record, asked: Question, chosen: Chosen, now: Moment) -> Record:
    """The record with the pick: the card's answer, which names the decision, and the decision
    by `lem` with the whole minutes the card waited."""
    task = record.task
    decision = Taken(
        id=len(task.decisions) + 1,
        at=now,
        what=asked.question,
        chose=chosen.label,
        why=chosen.why,
        by="lem",
        options=chosen.options,
        waited=int((now - asked.asked) / MINUTE),
    )
    answer = Answer(
        option="answered",
        label=chosen.label,
        source="session",
        at=chosen.at,
        decision=decision.id,
    )
    questions = tuple(
        replace(one, answer=answer) if one.id == asked.id else one
        for one in task.questions
    )
    record = replace(record, task=replace(task, questions=questions))
    return book.added(record, decision, now)


def said(decision: Taken) -> str:
    """The one line of the pick: what Lem took, when, and after how long."""
    stamp = decision.at.strftime(STAMP)
    waited = minutes(decision.waited or 0)
    return (
        f"Lem took the recommended option “{decision.chose}” at {stamp}: the card waited "
        f"{waited} with no answer of the owner."
    )


def of(task: Task, asked: Question) -> Taken | None:
    """The pick that answered the card, or None for an answer of the owner's."""
    number = asked.answer.decision if asked.answer else None
    found = (one for one in picks(task) if one.id == number)
    return next(found, None)


def picks(task: Task) -> tuple[Taken, ...]:
    """Each pick by time of the task."""
    return tuple(
        one
        for one in task.decisions
        if isinstance(one, Taken) and one.waited is not None
    )


def document(decision: Taken) -> str:
    """The name of the pick's event document in the task's folder."""
    return f"event-{decision.id}.md"
