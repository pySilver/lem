"""Whether a card of a task's session still waits for the owner on the task's record."""

from typing import TYPE_CHECKING

from lem.model.task.table import ENDED
from lem.records.holds import Parked, ReleaseHold

if TYPE_CHECKING:
    from lem.records.questions import Question
    from lem.records.task import Task


def why_closed(task: Task, asked: Question) -> str | None:
    """Why the question no longer waits, or None while the owner can answer it: a card of a
    task that is not ended, parked or held for a release."""
    if task.status in ENDED:
        return f"{task.slug} is {task.status}: an ended task stays ended"
    if asked.topic == "card" and not isinstance(task.hold, (Parked, ReleaseHold)):
        return None
    return f"{asked.id} no longer waits for the owner"
