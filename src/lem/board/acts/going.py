"""What the board's one act does (`session.py` is its address): go to a task's session, and open
one first when none carries it.

At the Mac the task's newest session is selected in agterm (`Terminal.select`, the owner's act
only). When no session carries the task, one opens first, with no focus, at the end of its
workspace of agterm, and is then selected: `lem session open SLUG --why dead` when the task had one
and `--why owner` when it never did; while a stop that the guard logged stands, a fresh one beside
the stopped one (`restarting.py`). Through the tailnet door the phone has no agterm: only the
session a task lacks opens, at the Mac. An open is put in the task's journal as his act
(`OwnerAct(act="session")`), from where he clicked.
"""

from functools import partial
from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.app.decisions.writing import updated
from lem.app.sessions import acts as sessions
from lem.app.sessions import log, opening, seen
from lem.board.acts import restarting
from lem.kernel.errors import Fault
from lem.records.journal.task import OwnerAct

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.records.record import Record

type Via = Literal["local", "door"]

ACT = "session"
SWITCHED = "Switched to the task’s session."
AT_THE_MAC = "It runs at the Mac: answer there, or in the task’s thread in your Inbox."


def stopped(acts: tuple[sessions.Act, ...], session: str) -> bool:
    """Whether the guard put a stop of the session on record."""
    return any(
        isinstance(act, sessions.Stopped) and log.same(act.session, session)
        for act in acts
    )


def carried(bound: Here, slug: str, now: datetime) -> str | None:
    """The task's newest session while it carries the task and no stop of the guard stands
    over it, as Lem keeps its id; else None."""
    acts = log.read(bound.folder(slug))
    newest = log.newest_open(acts)
    if newest is None or stopped(acts, newest.session):
        return None
    return newest.session if seen.look(bound).carries(newest, now) else None


def fresh(bound: Here, slug: str, now: datetime, *, before: bool) -> str:
    """A session of a task none of whose sessions carries it."""
    why = "dead" if before else "owner"
    made = opening.open_session(bound, slug, why, None, now)
    if made.already:
        return f"No session of {slug} was opened: its session “{made.name}” runs."
    return (
        f"A session of the task opened in agterm, “{made.name}”, at the end of its "
        f"workspace. {restarting.GOES_ON}"
    )


def opened(bound: Here, slug: str, now: datetime, via: Via) -> str:
    """Open the session the task needs, put his act in its journal, and say so."""
    acts = log.read(bound.folder(slug))
    newest = log.newest_open(acts)
    said = None
    if newest is not None and stopped(acts, newest.session):
        said = restarting.beside(bound, slug, now)
    if said is None:
        said = fresh(bound, slug, now, before=newest is not None)
    entry = OwnerAct(at=now, act=ACT, via=via)
    updated(bound.where.state, slug, partial(with_act, entry=entry))
    return said


def with_act(record: Record, entry: OwnerAct) -> Record:
    """The record with the act in its journal."""
    return replace(record, journal=(*record.journal, entry))


def gone_to(bound: Here, slug: str, via: Via, now: datetime) -> str:
    """Go to the task's session at the Mac, opened first when none carries it; through the
    door, open the one it lacks. What came of it; a refusal says why not, with its repair."""
    session = carried(bound, slug, now)
    if session is not None:
        return AT_THE_MAC if via == "door" else selected(bound, session, SWITCHED)
    said = opened(bound, slug, now, via)
    newest = log.newest_open(log.read(bound.folder(slug)))
    if via == "door" or newest is None:
        return said
    return selected(bound, newest.session, f"{said} agterm shows it.")


def selected(bound: Here, session: str, said: str) -> str:
    """Select `session` in agterm, and say `said`, with why agterm did not switch."""
    try:
        bound.ports.terminal.select(session)
    except Fault as fault:
        return f"{said} agterm did not switch: {fault}."
    return said
