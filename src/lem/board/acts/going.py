"""What the board's first act does (`session.py` is its address): go to a task's session, and open
one first when none carries it.

At the Mac the session that carries the task (`log.carrier`) is selected in agterm
(`Terminal.select`, the owner's act only). When no session carries the task, one opens first, with
no focus, at the end of its workspace of agterm, and is then selected: `lem session open SLUG --why
dead` when the task had one and `--why owner` when it never did; while a stop that the guard logged
stands as the task's row reads it (`guard_look.stop_stands`), a fresh one beside the stopped one
(`restarting.py`). A stop that work cleared is no stop: the click goes to the session that works
again. Through the tailnet door the phone has no agterm: only the session a task lacks opens, at the
Mac. An open that happened is put in the task's journal as his act (`OwnerAct(act="session")`), from
where he clicked; a click that found the task's session running opened nothing and writes nothing. A
select that agterm refused is a refusal that says what did happen.
"""

from functools import partial
from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.app.decisions.writing import updated
from lem.app.sessions import guard_look, log, opening, seen
from lem.board.acts import restarting
from lem.kernel.errors import Fault, Refusal
from lem.records.journal.task import OwnerAct

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.records.record import Record

type Via = Literal["local", "door"]

ACT = "session"
SWITCHED = "Switched to the task’s session."
AT_THE_MAC = (
    "It runs at the Mac. A line or the criteria of a talk wait in it there; any other "
    "question waits in the task’s thread in your Inbox, which a talk’s page shows over it."
)
RUNS = "The task’s session runs."


def carried(bound: Here, slug: str, now: datetime) -> str | None:
    """The session that carries the task (`log.carrier`) while it lives and no stop of the
    guard stands over it, as Lem keeps its id; else None."""
    acts = log.read(bound.folder(slug))
    newest = log.carrier(acts)
    if newest is None or guard_look.stop_stands(bound, slug, acts):
        return None
    return newest.session if seen.look(bound).carried(newest, acts, now) else None


def fresh(bound: Here, slug: str, now: datetime, *, before: bool) -> str | None:
    """A session of a task none of whose sessions carries it, and what came of it; None when
    the open found the task's session running, so that it opened nothing."""
    why = "dead" if before else "owner"
    made = opening.open_session(bound, slug, why, None, now)
    if made.already:
        return None
    return (
        f"A session of the task opened in agterm, “{made.name}”, at the end of its "
        f"workspace. {restarting.GOES_ON}"
    )


def opened(bound: Here, slug: str, now: datetime, via: Via) -> str | None:
    """Open the session the task needs, put his act in its journal, and say so; None when an
    open of the same moment, from another page, opened it first, or when the guard's look
    under the task's lock found that the stopped session works again. A task that had a session
    opens one `--why dead`, also when the owner's own session of its here shape let it go."""
    acts = log.read(bound.folder(slug))
    carrying = log.carrier(acts)
    said = None
    if carrying is not None and guard_look.stop_stands(bound, slug, acts):
        try:
            said = restarting.beside(bound, slug, now)
        except Refusal as refusal:
            if refusal.code != restarting.WORKS_AGAIN:
                raise
            return None
    if said is None:
        said = fresh(bound, slug, now, before=log.newest_open(acts) is not None)
    if said is None:
        return None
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
        return AT_THE_MAC if via == "door" else selected(bound, session, None)
    said = opened(bound, slug, now, via)
    if via == "door":
        return said or AT_THE_MAC
    newest = log.carrier(log.read(bound.folder(slug)))
    if newest is None:
        return said or RUNS
    return selected(bound, newest.session, said)


def selected(bound: Here, session: str, said: str | None) -> str:
    """Select `session` in agterm, and say what the click opened (`said`, None for nothing);
    refused, with what did happen, when agterm did not switch to it."""
    try:
        bound.ports.terminal.select(session)
    except Fault as fault:
        done = said or RUNS
        raise Refusal(
            "not-switched",
            f"{done} agterm did not switch to it: {fault}.",
            "select the session in agterm",
        ) from fault
    return SWITCHED if said is None else f"{said} agterm shows it."
