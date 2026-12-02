"""The row of a due step that a task's session did not start (the plan's gate 4, 2026-12-01:
"a step that is due and does not start shows as stalled").

A task in its landing (ready, landing, open, or landed with its worktree there), with no hold,
whose due step is its live session's by the rule of who takes it (`model/owner/due.py`), and whose
session shows no sign of work for the guard's time, QUIET_SECONDS: no turn that runs, no shell
command, no event of the task but the owner's acts, no open of a session, and no sign of the
session when its signs read (the guard's clock, `app/sessions/guard_due.py`). Its row is the
stop's kind with no stop logged, and names the step when the record names it; it goes when the
step moves or a sign of work shows. Lem sends nothing for it and opens nothing: the row is all.
The owner's number, 2026-11-22: "lets try 45min". A session that is gone, or deaf to a wake, has
the row of the session it lacks instead (`need.py`); one the list cannot see has none.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

from lem.model.landing import taker
from lem.model.owner import due
from lem.model.owner.looks import Row
from lem.records.journal.task import OwnerAct

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.model.owner.looks import Look, Rows, Session
    from lem.records.base import Moment
    from lem.records.task import Task

# The guard's time with no sign of work, which the guard of a stopped session reads too.
QUIET_SECONDS = 2700
QUIET = timedelta(seconds=QUIET_SECONDS)
# The statuses of a task in its landing, whose due step may be its session's.
LANDING = frozenset(("ready", "landing", "open", "landed"))


def rows(look: Look, tasks: Mapping[str, Task], now: Moment) -> Rows:
    """The row of the task's due step that its session did not start, or none."""
    quiet = stalled(look, tasks, now)
    return () if quiet is None else (stalled_row(look, quiet),)


def stalled(look: Look, tasks: Mapping[str, Task], now: Moment) -> Moment | None:
    """The newest sign of work of a task in its landing whose due step is its live session's,
    when that sign is QUIET old or older; else None, also when the list cannot tell."""
    task, session = look.record.task, look.session
    if task.hold is not None or task.status not in LANDING:
        return None
    if session is None or not session.live or session.working or session.shell:
        return None
    if task.status == "landed" and not look.worktree:
        return None
    if due.actor_of(look, tasks.values()) != taker.SESSION:
        return None
    since = signed(look, session)
    return since if now - since >= QUIET else None


def signed(look: Look, session: Session) -> Moment:
    """The newest sign of work: the task's newest event but the owner's acts, the open of its
    session, and the session's own sign when its signs read."""
    journal = look.record.journal
    work = [entry.at for entry in journal if not isinstance(entry, OwnerAct)]
    own = [session.sign] if session.signs and session.sign is not None else []
    return max((*work, *own, session.since))


def stalled_row(look: Look, since: Moment) -> Row:
    """The row of a due step of the task's session that did not start: the stop's kind, with
    no stop logged, and the step when the record names it."""
    slug = look.record.task.slug
    found = due.due_of(look)
    return Row(
        kind="stopped",
        key=f"stopped:{slug}",
        task=slug,
        since=since,
        stalled=True,
        step=None if found is None else found.step,
    )
