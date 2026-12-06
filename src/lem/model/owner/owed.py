"""Whether a task that goes alone by the owner's "busy" still owes him something, which the same
"busy" heard again from a joined machine, or tried again at a look of the board server's Inbox
poll, sweeps (`app/owner/busy_task.py`; `docs/plans/2026-12-05-go-alone-review-fixes.md`, task 2;
`addons/inbox/busy_retry.py`): a question of his open that the sweep takes, or an effect of its
asks still due. A task that owes nothing is not swept, so a look of the joined machines, which may
run every 5 seconds (`addons/peers/look.py`, `LIST_FRESH`), or of the Inbox, every 10 seconds
(`addons/inbox/schedule.py`, `INTERVAL`), reads no Inbox and writes no record for it.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.model.asks import made
from lem.model.owner import alone

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.busy import Busy
    from lem.records.record import Record
    from lem.records.task import Task


def taken_by_sweep(ask: Ask, *, criteria_his: bool) -> bool:
    """Whether the ask has a question that waits and that the sweep takes: every ask but the
    criteria's of a request somebody else wrote, which waits for his yes."""
    return made.waiting(ask) and not (criteria_his and ask.criteria is not None)


def asked(record: Record, *, criteria_his: bool) -> bool:
    """Whether a question of the owner's that the sweep takes is open in the task's record."""
    return open_in(record.task, criteria_his=criteria_his)


def open_in(task: Task, *, criteria_his: bool) -> bool:
    """Whether a question of the owner's that the sweep takes is open in the task: also what
    keeps his wait's row while a sweep could not take it (`model/owner/turns.py`)."""
    picked = partial(taken_by_sweep, criteria_his=criteria_his)
    return any(map(picked, task.asks))


def effect_due(record: Record) -> bool:
    """Whether an effect of the task's asks is still due."""
    return any(ask.due for ask in record.task.asks)


def owes(record: Record, now: Busy) -> bool:
    """Whether the task goes alone by the "busy" `now` and its asks still owe the owner
    something: a question of his open that the sweep takes, or an effect still due."""
    rule = alone.alone(record.task, now)
    if rule.by != "busy":
        return False
    return asked(record, criteria_his=rule.criteria_his) or effect_due(record)
