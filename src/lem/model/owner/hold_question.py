"""The question of a task's wait for the owner's yes to its criteria, for the readers of his No
typed in its session (`lem criteria change --typed`), which waits for the task's session to take
it: the change of the criteria, or the same text asked again."""

from typing import TYPE_CHECKING

from lem.model.criteria import waits
from lem.model.task.claim import ENDED

if TYPE_CHECKING:
    from lem.records.questions import Question
    from lem.records.task import Task


def active(task: Task) -> Question | None:
    """The question of the criteria's wait of a task that is not ended."""
    if task.status in ENDED or waits.hold_of(task) is None:
        return None
    return waits.question_of(task)


def pending_answer(task: Task) -> Question | None:
    """An answer to the criteria's wait which its session has yet to take."""
    asked = active(task)
    if asked is None or asked.answer is None or asked.took_effect is not None:
        return None
    return asked


def asked_id(task: Task) -> str | None:
    """The last part, after its last colon, of the id of the criteria's question that waits
    (`criterion:SLUG:20261203T222726Z-3` gives `20261203T222726Z-3`): the folder of the copy of
    `criteria.md` that the question's Inbox message attaches, so that a note on the copy names
    the question it was put on; None when the criteria wait for nothing.

    A first wait (`lem task read SLUG --wait criteria`) records no question: its answer records
    the one of the hold's start, as `waits.question` gives it, so that one is the id here."""
    hold = None if task.status in ENDED else waits.hold_of(task)
    if hold is None:
        return None
    asked = waits.question_of(task) or waits.question(task, hold.since, None)
    return asked.id.rpartition(":")[2]
