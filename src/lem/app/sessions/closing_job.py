"""`lem session close-job`: the last step of a scheduled night, and of a scheduled retro or scan
that sent the owner no review to answer, whose session no task owns: close it once the owner has
left it.

Its session is the caller's or the one named. In a repository it refuses a session that Lem opened
for a task, with the line that closes it under its task. Anywhere it refuses a session whose agent
no job started with the job's line as its last word (`agents.job_line`): a session where the owner
typed `/lem retro` into an agent he started himself stays his. It refuses a session the terminal
gives no selected mark for, as a task's close does (`seen.Unmarked`). A scan runs in any folder,
one outside git too, where no task's session can be: there only the terminal is read
(`close_job_anywhere`). It puts nothing on record: a record names its task, and a job's session has
none.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import agents, log, seen
from lem.app.sessions.acts import Open
from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.app.sessions.here import Here
    from lem.ports.terminal import Pane, Terminal


class JobClosed(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The job's session, its line, and whether Lem closed it (false: agterm had it no
    more)."""

    session: str
    job: str | None
    closed: bool


type Pause = Callable[[float], None]


def session_of(named: str | None, caller: str | None) -> str:
    """The session named, else the caller's; refused outside agterm."""
    session = named or caller
    if not session:
        raise Refusal(
            "no-session",
            "no session to close: this runs in no session of agterm",
            "run it in the job's own agterm session, or name it with --session ID",
        )
    return session


def close_job(here: Here, named: str | None, every: float, pause: Pause) -> JobClosed:
    """Close the job's session once the owner has left it; refused for a task's session."""
    session = session_of(named, here.caller)
    owned(here, session)
    return closed(here.ports.terminal, session, every, pause)


def close_job_anywhere(
    terminal: Terminal, named: str | None, every: float, pause: Pause
) -> JobClosed:
    """Close the job's session once the owner has left it, from a folder in no workspace,
    where no task's session can be."""
    return closed(terminal, session_of(named, terminal.here()), every, pause)


def closed(terminal: Terminal, session: str, every: float, pause: Pause) -> JobClosed:
    """Close the job's session `session` once the owner has left it."""
    line = job_of(terminal, session)
    pane = looked(terminal, session)
    while pane is not None and pane.selected:
        pause(every)
        pane = looked(terminal, session)
    if pane is None or line is None:
        return JobClosed(session=session, job=line, closed=False)
    terminal.close(pane.id, when_unselected=True)
    return JobClosed(session=session, job=line, closed=True)


def looked(terminal: Terminal, session: str) -> Pane | None:
    """The session as the terminal lists it now, None when it is gone; refused when the
    terminal gives no selected mark for it (`seen.Unmarked`)."""
    listed = seen.panes_of(terminal).get(session.upper())
    return seen.marked(listed, session)


def owned(here: Here, session: str) -> None:
    """Refuse a session that Lem opened for a task: it closes under its task."""
    for record in tasks.every(here.where.state):
        folder = here.folder(record.task.slug)
        acts = log.of_session(log.read(folder), session)
        if any(isinstance(act, Open) for act in acts):
            slug = record.task.slug
            raise Refusal(
                "task-session",
                f"{session} is the session of the task {slug}, and a task's session closes "
                "under its task",
                f"lem session close {slug} --session {session} --why ended --when-unselected",
            )


def job_of(terminal: Terminal, session: str) -> str | None:
    """The job's line of the session; refused for one no job started, None for one agterm
    has no more, and refused when agterm cannot give its tree (`seen.Unlisted`)."""
    # Read for its refusal only: the programs of the panes say nothing of an unreadable tree.
    seen.panes_of(terminal)
    found = seen.grounds_of(terminal)
    if session.upper() not in found:
        return None
    ground = found[session.upper()]
    line = agents.job_line(ground)
    if line is None:
        raise Refusal(
            "not-a-job",
            f"the session {session} is the owner's: no scheduled job started its agent for "
            f"this run, since its command {ground!r} does not end in "
            "/lem night, /lem night N, /lem retro or /lem scan",
            "it stays open, and the owner closes it himself",
        )
    return line
