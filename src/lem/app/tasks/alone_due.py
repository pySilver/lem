"""The run of the due effects of a task that goes alone by the owner's "busy", alone, when the same
"busy" heard again finds only an effect still due and no question of his open
(`app/owner/busy_task.py`, `one_owed`; `docs/plans/2026-12-05-go-alone-review-fixes.md`, task 2).

It runs on the record read through the release stop, as the sweep reads it
(`app/tasks/release.py`, `checked`), so that a task begun two releases back runs no effect, and
wakes the task's live session only when the run cleared one. A run that gives no answer
(`Unanswered`) leaves the task with why, as a refusal does; a wake that gives no answer after the
run is said on the task (`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, task 1).
"""

from typing import TYPE_CHECKING

from lem.app.tasks import alone_acts, alone_one, alone_unanswered, release
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.tasks.alone_reach import Reach
    from lem.records.record import Record


def dues(record: Record) -> int:
    """How many effects the task's asks still owe."""
    return sum(len(ask.due) for ask in record.task.asks)


def effects_ran(reach: Reach, record: Record) -> alone_one.Went | str:
    """The run of the due effects of the task `record` alone: `SLUG: WHY` for a task the
    release stop holds or a run that gives no answer; its live session is woken when fewer
    effects are due after the run than in `record`."""
    slug = record.task.slug
    state = reach.here.where.state
    try:
        failed = alone_acts.ran(reach, release.checked(state, slug))
    except Refusal as refusal:
        return f"{slug}: {refusal.why}"
    except Unanswered as unanswered:
        return f"{slug}: {unanswered}"
    went = alone_one.Went(task=slug, changed=False, due=failed)
    if dues(tasks.read(state, slug)) >= dues(record):
        return went
    return went.rung(alone_unanswered.woke(reach.here, slug, clock.now()))
