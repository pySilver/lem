"""The row of a due step that a task's session did not start (the plan's gate 4, 2026-12-01:
"a step that is due and does not start shows as stalled").

Only where the guard of a stopped session does not watch: a task `open`, or `landed` while its
worktree is there. In `building`, `ready` and `landing` the guard's own status message, fresh
session and stop are the signal. The task has no hold and no other row (`waiting.rows_of`: his
own rows win). Its due step is its live session's by the rule
of who takes it (`model/owner/due.py`), and that session's signs read and show no work for the
guard's time, QUIET_SECONDS: no turn that runs, no shell command, no sign of the session, no
event of the task but the owner's acts, and no open of a session. Signs that do not read are
unknown, and unknown gives no row, as does a session that waits for the plan limit (the card's chip
says that wait). Its row is the stop's kind with no stop logged, and names the
step; it goes when the step moves or a sign of work shows. The row sends nothing and opens
nothing: the board's server wakes an open task's session once for its own step that is free to
run, for its tip and base, when no turn of it runs (`board/duties/merge_wakes.py`), and the row
is for a step that still did not move after that. The owner's number, 2026-11-22: "lets try
45min".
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
# The statuses of a landing that the guard does not watch.
UNGUARDED = frozenset(("open", "landed"))


def rows(look: Look, tasks: Mapping[str, Task], now: Moment) -> Rows:
    """The row of the task's due step that its session did not start, or none."""
    quiet = stalled(look, tasks, now)
    return () if quiet is None else (stalled_row(look, quiet),)


def stalled(look: Look, tasks: Mapping[str, Task], now: Moment) -> Moment | None:
    """The newest sign of work of an open or landed task whose due step is its live
    session's, when that sign is QUIET old or older; else None, also when the list cannot
    tell. The cheap facts first; the rule last, for a quiet task only."""
    session = look.session
    if session is None or session.sign is None or not watched(look, session):
        return None
    since = signed(look, session, session.sign)
    if now - since < QUIET:
        return None
    return since if due.actor_of(look, tasks.values()) == taker.SESSION else None


def watched(look: Look, session: Session) -> bool:
    """Whether the row may show for the task: open, or landed with its worktree, with no hold,
    and its session lives, its signs read, no turn and no shell command of it runs, and it does
    not wait for the plan limit."""
    task = look.record.task
    if task.hold is not None or task.status not in UNGUARDED:
        return False
    if task.status == "landed" and not look.worktree:
        return False
    readable = session.live and session.signs and session.waits is None
    return readable and not session.working and not session.shell


def signed(look: Look, session: Session, sign: Moment) -> Moment:
    """The newest sign of work: the session's own sign, its open, and the task's newest event
    but the owner's acts, read from the end of the journal."""
    journal = look.record.journal
    work = next(
        (entry.at for entry in reversed(journal) if not isinstance(entry, OwnerAct)),
        sign,
    )
    return max(sign, session.since, work)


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
