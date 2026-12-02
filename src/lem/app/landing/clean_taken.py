"""Which landed tasks the board server cleans itself (`board/duties/clean.py`), which the wake of
the cleanup (`board/duties/conflict.py`, `app/sessions/waking.py`) reads too: the rule of who
takes a due step (`model/landing/taker.py`), with whether a part names the task read from the
state folder (`app/tasks/parts.py`), while its record says the cleanup is due (`phases.settled`,
the rule of `lem land next`), with or without its worktree."""

from typing import TYPE_CHECKING

from lem.app.tasks import parts
from lem.model.landing import phases, taker

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record


def facts(state: Path, record: Record) -> taker.Facts:
    """What the rule reads of a task's cleanup beside its record: whether a part names it."""
    return taker.Facts(feature=parts.named(state, record.task))


def takes(state: Path, record: Record) -> bool:
    """Whether the server takes the task's cleanup, done or due."""
    task = record.task
    if task.status != "landed":
        return False
    return taker.cleans(record, feature=parts.named(state, task))


def due(state: Path, record: Record) -> bool:
    """Whether the server takes the task's cleanup and the record says it is due."""
    settled = phases.settled(record)
    if settled is None or settled.step != "clean":
        return False
    return taker.actor(record, settled, facts(state, record)) == taker.SERVER
