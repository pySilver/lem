"""Whether a task's request is his own sentence: with the night (`Task.night`), what decides
who may approve its criteria."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.records.record import Record


def not_his(record: Record) -> str | None:
    """Why the task's request is not the owner's own sentence, or None when it is: the night
    opened it, or someone else wrote it."""
    task = record.task
    if task.night is not None:
        return f"the night of {task.night} opened it"
    if task.shape is not None and task.shape.someone_else:
        return "someone else wrote its request"
    return None
