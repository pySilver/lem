"""The guard's look at a task now: its timeline, and the facts of the session that carries it
(`log.carrier`), in the pane its open names, as the terminal and the harness give them
(`session.guard_look` on `main`).

The guard's tick reads the terminal and the transcripts of every task once, and judges each task
it watches from that read; nothing of it is kept for the next tick. The step it picks looks again
in the task's lock, with one read of its own (`guard_steps.stepped`), so the tick's read only picks
which steps to try. The pane a step's line goes to comes from the same read (`Looked.to`); a
session whose pane the read cannot place is not alive, so the guard takes no step for it."""

from typing import TYPE_CHECKING

from lem.app.sessions import log, seen, signs
from lem.app.sessions.acts import Close, Missed, Open, Stopped, Tried, Wake, Worked
from lem.app.sessions.guard_rule import OPEN, Event, Facts, Timeline, watched
from lem.app.sessions.listing import Look
from lem.ports.terminal import Pane
from lem.records.base import Frozen
from lem.records.journal.task import OwnerAct
from lem.store import tasks

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.acts import Act
    from lem.app.sessions.guard_rule import Kind
    from lem.app.sessions.here import Here
    from lem.records.record import Record


# The board's wake after a newer Lem lifted the task's hold of a release.
LIFTED = "lifted"


class Looked(Frozen, frozen=True, kw_only=True):
    """The task's timeline, the facts of the session that carries it, that session, and the
    pane a line to its task's agent goes to (`Seen.to`), None when the read cannot place it."""

    line: Timeline
    facts: Facts
    session: str | None
    to: str | None = None


def looked(here: Here, slug: str, now: datetime, look: Look | None = None) -> Looked:
    """The guard's look at the task `slug` now: its record and its acts read now, and the
    terminal and the transcripts of every task as the guard's tick read them once (`look`),
    or, with none, one read of the terminal now and the task's own transcripts, as the step in
    the task's lock reads them (`guard_steps`)."""
    record = tasks.read(here.where.state, slug)
    acts = log.read(here.folder(slug))
    newest = log.carrier(acts)
    sight = own_look(here, slug) if look is None else look
    return Looked(
        line=timeline(record, acts),
        facts=facts_of(here, record, acts, now, sight),
        session=newest.session if newest else None,
        to=sight.shown.to(newest),
    )


def own_look(here: Here, slug: str) -> Look:
    """One read of the terminal now, and the transcripts of the task `slug` alone, which the
    harness reads when the facts ask for them."""
    harness = here.ports.harness
    return Look(
        shown=seen.look(here), counted=lambda: {slug: harness.transcripts(slug)}
    )


def facts_of(
    here: Here, record: Record, acts: tuple[Act, ...], now: datetime, look: Look
) -> Facts:
    """The facts of the session that carries the task by its acts `acts`: it lives with an
    agent in the pane its open names, and its signs, each transcript's process read now and its
    end again when its stamp moved. The terminal and the transcripts come from `look`. A
    session whose pane the read cannot place, or that Lem closed, is not alive."""
    guarded = watched(record.task)
    newest = log.carrier(acts)
    pane = look.shown.carried(newest, acts, now)
    if newest is None or not isinstance(pane, Pane):
        return Facts(guarded=guarded, alive=False)
    if not look.agent(newest, pane):
        return Facts(guarded=guarded, alive=False)
    task = record.task.slug
    read = signs.read_signs(here, task, pane.id, now, counted_of(look, task))
    return Facts(
        guarded=guarded,
        alive=True,
        busy=read.shell or (not read.signs and read.turn == "runs"),
        read=read.signs,
        sign=read.progress(),
        interrupted=read.ended if read.interrupted and not read.signs else None,
        limit=read.limit is not None,
    )


def counted_of(look: Look, slug: str) -> signs.Counted:
    """The transcripts of the task `slug` as the read `look` gave them."""
    return look.counted().get(slug, ())


def timeline(record: Record, acts: tuple[Act, ...]) -> Timeline:
    """The task's work and Lem's acts on its sessions, oldest first; in one second the acts
    come before the work."""
    entries = (entry for entry in record.journal if not isinstance(entry, OwnerAct))
    work = (Event(kind="work", at=entry.at) for entry in entries)
    events = [*filter(None, map(event_of, acts)), *work]
    return Timeline(events=tuple(sorted(events, key=order)))


def stop_stands(here: Here, slug: str, acts: tuple[Act, ...]) -> bool:
    """Whether the guard's stop stands over the task `slug` now, as its row on the board reads
    it, from its session acts `acts`: the guard watches the task, and no work after its status
    message, no turn that answered it and no open after it cleared the stop."""
    record = tasks.read(here.where.state, slug)
    return watched(record.task) and timeline(record, acts).stop_stands() is not None


def order(event: Event) -> tuple[datetime, bool]:
    """The place of an event in the timeline: its moment, and in one second the acts first."""
    return event.at, event.kind == "work"


def event_of(act: Act) -> Event | None:
    """An act on the task's sessions as an event of the timeline; a close, a wake the terminal
    did not take and a try of the plan limit's wake line are none. The board's wake after a
    newer Lem lifted the task's hold of a release (`lifted`) reads as an open, so that the
    quiet clock and the stop start again from it, and a status wake before it counts no
    more."""
    if isinstance(act, Close | Missed | Tried):
        return None
    if isinstance(act, Open):
        return Event(kind=OPEN, at=act.at, why=act.why)
    if isinstance(act, Wake):
        kind: Kind = OPEN if act.why == LIFTED else "wake"
        return Event(kind=kind, at=act.at, why=act.why, unread=act.unread)
    if isinstance(act, Stopped):
        return Event(kind="stopped", at=act.at, unread=act.unread)
    turn = act.turn if isinstance(act, Worked) else None
    return Event(kind="worked", at=act.at, turn=turn)
