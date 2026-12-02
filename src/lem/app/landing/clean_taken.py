"""Which landed tasks the board server cleans itself (`board/duties/clean.py`), which the wake of
the cleanup (`board/duties/conflict.py`, `app/sessions/waking.py`) reads too: a landed task with no
hold, no tracker ticket, and that is no feature and no part of one, while its record says the
cleanup is due (`phases.settled`, the rule of `lem land next`), with or without its worktree."""

from typing import TYPE_CHECKING

from lem.app.tasks import parts
from lem.model.landing import phases

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record


def takes(state: Path, record: Record) -> bool:
    """Whether the server takes the task's cleanup, done or due."""
    task = record.task
    if task.status != "landed" or task.hold is not None or record.landing is None:
        return False
    if task.ticket is not None or task.part_of:
        return False
    return not parts.named(state, task)


def due(state: Path, record: Record) -> bool:
    """Whether the server takes the task's cleanup and the record says it is due."""
    settled = phases.settled(record)
    return settled is not None and settled.step == "clean" and takes(state, record)
