"""Whether a task runs without the owner, and whether its request is his own sentence: what
decides who may approve its criteria."""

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


def alone(record: Record) -> bool:
    """Whether the task runs without the owner: a night's task. The criteria page's own waiter
    approves without him by his rule of a pick by time (`app/criteria/by_time.py`), and says
    so itself."""
    return record.task.night is not None
