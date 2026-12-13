"""The hold of a refusal that only the owner clears
(`docs/plans/2026-12-11-owner-refusals-hold-the-task.md`, task 1), in two forms, each a `Blocked`
with the old keys only (the owner's O17a), told by the first words of its `why` as
`review_stop.waiting` tells the stop's, so that Lem 0.4.29 reads it as any block:

- the hold of a release, "waits for a release of Lem after VERSION: ...": Lem's own lines make
  the body of a pull request too long, or a task's session cannot go on without a command that
  only its plugin's newer release has (`lem task wait-app`, `app/tasks/wait_app.py`), and only a
  newer Lem clears it. The read of the record
  lifts it once a newer Lem runs (`store/release_wait.py`), and the board's server wakes the
  task's session with `lem: SLUG lifted` (`board/duties/lifted.py`). Until then the move table
  refuses every move but a drop (`model/task/table.py`).
- the hold of the owner's step, "waits for the owner's step: ...": his go on, a move to the
  status the task has (`lem task move SLUG STATUS --line "go on"`), clears it and keeps the
  status, as every move clears a block (`model/task/holds.py`).

Either form keeps the task's status. While one stands, the landing waits on it (`due`, read by
`phases` and `model/owner/due.py`), `lem land start` refuses with its `why`
(`start_said.held`), and the guard watches the task not (`guard_rule.watched`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing.world import Due
from lem.records.holds import Blocked
from lem.records.journal.task import StateNoted
from lem.store.release_wait import OPENING, waited

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Task

# The opening of the `why` of the hold of the owner's step.
STEP = "waits for the owner's step:"
BLOCKED = "blocked"


def put(record: Record, hold: Blocked) -> Record:
    """The record with `hold` on its task, its status kept, and the hold in its journal at the
    hold's moment; a task that a hold keeps already stays as it is."""
    task = record.task
    if task.hold is not None:
        return record
    line = hold.why
    entry = StateNoted(at=hold.since, status=task.status, hold=BLOCKED, line=line)
    return replace(
        record, task=replace(task, hold=hold), journal=(*record.journal, entry)
    )


def of_release(
    slug: str, *, running: str, why: str, now: Moment, fix: str | None = None
) -> Blocked:
    """The hold of the task `slug` that waits for a release of Lem after `running`, the
    release that refused, for the refusal's `why`, with `fix`, what lifts it; with none, the
    fix of a release made on the owner's word, then the landing's step taken again."""
    landing = (
        f"a release of Lem after {running}, on the owner's word, lifts the hold; then "
        f"the task's session runs lem land next {slug} and takes the refused step again"
    )
    told = f"{OPENING} {running}: {why}"
    return Blocked(why=told, fix=fix or landing, since=now)


def of_step(task: Task, *, why: str, fix: str, now: Moment) -> Blocked:
    """The hold of `task` that waits for the owner's step `fix`, for the refusal's `why`; his
    go on, a move to the status the task has, clears it."""
    command = f'lem task move {task.slug} {task.status} --line "go on"'
    return Blocked(
        why=f"{STEP} {why}",
        fix=f"{fix}; on the owner's go on, {command} clears the hold",
        since=now,
    )


def released(record: Record, *, running: str, why: str, now: Moment) -> Record:
    """The record with the hold of a release after `running` (`of_release`), as `put` puts
    it."""
    hold = of_release(record.task.slug, running=running, why=why, now=now)
    return put(record, hold)


def stepped(record: Record, *, why: str, fix: str, now: Moment) -> Record:
    """The record with the hold of the owner's step `fix` (`of_step`), as `put` puts it."""
    return put(record, of_step(record.task, why=why, fix=fix, now=now))


def release_of(task: Task) -> str | None:
    """The release that the task's hold of a release waits to be passed, as `0.4.29`; None
    for another hold or none."""
    return waited(task.hold)


def step_of(task: Task) -> Blocked | None:
    """The task's hold of the owner's step; None for another hold or none."""
    hold = task.hold
    if isinstance(hold, Blocked) and hold.why.startswith(f"{STEP} "):
        return hold
    return None


def held(task: Task) -> Blocked | None:
    """The task's hold of either form; None for another hold or none."""
    hold = task.hold
    if release_of(task) is not None and isinstance(hold, Blocked):
        return hold
    return step_of(task)


def due(record: Record) -> Due | None:
    """The wait on the task's hold of either form, with its `why` and its `fix`; None while
    neither stands."""
    hold = held(record.task)
    if hold is None:
        return None
    return Due(step="wait", why=f"{hold.why}; {hold.fix}")
