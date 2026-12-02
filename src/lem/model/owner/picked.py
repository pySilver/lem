"""The record of a pick by time (`pick.py`), which the card's answer transaction writes in one
write (`app/asking/ends.py`): the card's answer, which names the pick's decision, and the
decision by `lem` with the minutes the card waited; the line that says it; and the name of its
event's document in the task's folder.

A pick is a decision of the shared row of numbers, so its document `event-N.md` is named by it.
The first answer counts (`answers.answer`): an answer of the owner's that came first stands.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.decisions import book
from lem.model.owner import answers, pick
from lem.records.base import Frozen
from lem.records.decisions import Taken

if TYPE_CHECKING:
    from lem.records.questions import Answer, Question
    from lem.records.record import Record
    from lem.records.task import Task

STAMP = "%Y-%m-%d %H:%M UTC"


class Chosen(Frozen, frozen=True, kw_only=True):
    """The card's recommended option as the pick takes it: its label and why, and the labels of
    every option."""

    label: str
    why: str
    options: tuple[str, ...]


def taken(record: Record, asked: Question, answer: Answer, chosen: Chosen) -> Record:
    """The record with the pick, while the card may still be taken: the card's answer, which
    names the decision, and the decision by `lem` with the whole minutes the card waited."""
    found = current(record, asked)
    number = len(record.task.decisions) + 1
    given = replace(answer, decision=number)
    task = answers.answer(record.task, asked.id, asked.digest, given)
    decision = Taken(
        id=number,
        at=answer.at,
        what=asked.question,
        chose=chosen.label,
        why=chosen.why,
        by="lem",
        options=chosen.options,
        waited=int((answer.at - found.asked) / pick.MINUTE),
    )
    return book.added(replace(record, task=task), decision, answer.at)


def current(record: Record, asked: Question) -> Question:
    """The card as the record holds it now; refused when it may no longer be taken."""
    same = [one for one in record.task.questions if one.id == asked.id]
    if same and pick.takeable(record, same[0]):
        return same[0]
    slug = record.task.slug
    raise Refusal(
        "pick-late",
        f"{asked.id} of {slug} may no longer be taken",
        "the card waits for the owner's answer",
    )


def said(decision: Taken) -> str:
    """The one line of the pick: what Lem took, when, and after how long."""
    stamp = decision.at.strftime(STAMP)
    waited = pick.minutes(decision.waited or 0)
    return (
        f"Lem took the recommended option “{decision.chose}” at {stamp}: the card waited "
        f"{waited} with no answer of the owner."
    )


def of(task: Task, number: int | None) -> Taken | None:
    """The pick of the number `number` (a card's `Answer.decision`), or None: no pick of that
    number, or no number, as of an answer of the owner's."""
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
