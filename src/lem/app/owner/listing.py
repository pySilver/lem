"""`lem waiting`: everything that waits for the owner, from the records that hold it; nothing
here decides or writes (`project.cmd_waiting` on `main`).

Its rows are the rows of the board's "Waits for you", so that the terminal and the phone list the
same; each group holds the rows of one kind, `tasks` the same rows grouped by task as the board's
stacks, `lines` the lines of an open that wait with no task (`line_looks.py`), and `count` the
tasks that wait and the lines. With a task named, only that task's, and no line: a line is no
task's. `told` gives them with the lines of a bare `/lem` beside them (`said.py`).
"""

from datetime import timedelta
from typing import TYPE_CHECKING, NamedTuple

from lem.app import task_reads
from lem.app.owner import looking, said, scope, stacks
from lem.app.owner.listed import ForgeSeen, Known, NightReport, Waiting
from lem.app.sessions import here as session_here
from lem.settings.load import settings_of
from lem.store import tasks

if TYPE_CHECKING:
    from datetime import date, datetime
    from pathlib import Path

NIGHTS = "night"


class Told(NamedTuple):
    """What waits for the owner, and its lines as a bare `/lem` says them."""

    waiting: Waiting
    say: str


def told(
    folder: Path,
    slug: str | None,
    now: datetime,
    link: said.Link | None,
) -> Told:
    """What waits for the owner in the workspace of `folder`, or for its task `slug`, at the
    moment `now` and its local day, and its lines with each thread's address by `link` (with
    none, a line names the thread by its task). A task record that does not read is a line of
    what Lem cannot see, so that the `say` does not call the list whole."""
    today = now.astimezone().date()
    found, mine, unread = gathered(folder, slug, now, today)
    unseen = said.unseen_of(found.sessions, found.forge, unread)
    return Told(waiting=found, say=said.said(mine, unseen, link, found.lines))


def gathered(
    folder: Path, slug: str | None, now: datetime, today: date
) -> tuple[Waiting, scope.Scope, tuple[str, ...]]:
    """What waits for the owner, the rows and looks it is made of, and the line of each task
    record and each line's file that does not read, which standard error says too."""
    here = session_here.bound(folder)
    loaded = settings_of(here.where.checkout, git=here.ports.git, home=here.home)
    if slug is not None:
        tasks.read(here.where.state, slug)
    seen = looking.looked(here, now, loaded.settings.branch, own_land=loaded.own_land)
    task_reads.warned(seen.unread)
    task_reads.warned(seen.lines_unread)
    mine = scope.scoped(seen, slug, now)
    found = waiting_of(mine, seen, night_report(here.where.state, today))
    return found, mine, (*seen.unread, *seen.lines_unread)


def waiting_of(
    mine: scope.Scope, seen: looking.Looked, report: NightReport | None
) -> Waiting:
    """Each group of what waits in `mine`, the lines of an open that wait (none for one task),
    the board's rows and stacks, what the look `seen` knows of the sessions and the forge, last
    night's report and the parked tasks."""
    stacked = stacks.stacked(mine)
    lined = seen.lines if mine.slug is None else ()
    return Waiting(
        breakers=scope.breakers(mine),
        rows=stacks.keyed(mine),
        tasks=stacked,
        sessions=Known(known=seen.unknown is None, said=seen.unknown),
        forge=ForgeSeen(looked=seen.forge.looked, said=seen.forge.said),
        night_report=report,
        parked=stacks.parked(mine),
        lines=lined,
        count=len(stacked) + len(lined),
        **scope.grouped(mine),
    )


def night_report(state: Path, today: date) -> NightReport | None:
    """The report of last night: a night writes it under the day it started, so today's or
    yesterday's, by the local day."""
    for day in (today, today - timedelta(days=1)):
        path = state / NIGHTS / f"{day.isoformat()}.md"
        if path.is_file():
            return NightReport(date=day, path=str(path))
    return None
