"""The tasks' sessions as the list of what waits reads them (`project.waiting_sessions` and
`board_model.stopped_of` on `main`): each task's newest session, or why the terminal could not
say; the guard's stop that stands, only over a task the guard watches whose session still
lives, since a stopped session that is gone from the terminal is a task with no session
instead; and whether the board's server gave a queued task its turn, from Lem's acts on its
sessions. Since when a session waits for the plan limit, and the next try, come from the session
list, which reads them from the record of the wait (`listing.waits_of`); so does whether the wake
line of that wait waits unread in the session's mailbox, which the session's name as the list
gives it says (`Session.wake_unread_in`)."""

from typing import TYPE_CHECKING

import msgspec

from lem.app.sessions import agents, guard_look, guard_rule, listing, log
from lem.app.sessions.acts import Close, Open, Wake
from lem.kernel.errors import Refusal
from lem.model.owner import need
from lem.model.owner.looks import Session, Stop
from lem.ports.terminal import Unreadable

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime

    from lem.app.sessions.acts import Act
    from lem.app.sessions.here import Here
    from lem.ports.terminal import Foreground
    from lem.records.record import Record

type Listed = dict[str, listing.Listed]


def demo_open(acts: tuple[Act, ...]) -> Open | None:
    """The session that carries the task in demo data, while no close of it came after."""
    newest = log.carrier(acts)
    if newest is None:
        return None
    closes = (act for act in acts if isinstance(act, Close))
    ended = any(
        log.same(close.session, newest.session)
        for close in closes
        if close.at >= newest.at
    )
    return None if ended else newest


def demo_session(record: Record, acts: tuple[Act, ...]) -> Session:
    """The demo's newest opened session lives until Lem closed it."""
    opened = demo_open(acts)
    if opened is None:
        return Session(live=False, since=record.task.opened, gone=True)
    return Session(live=True, since=opened.at)


def sessions_of(
    here: Here, now: datetime, records: tuple[Record, ...], *, demo: bool = False
) -> tuple[Listed, str | None]:
    """The session that carries each task, by task, or none and why the terminal could not
    say."""
    if demo:
        return {}, None
    try:
        found = listing.list_sessions(here, now, records=records)
    except Refusal as refusal:
        return {}, f"the task sessions are not known: {refusal.why}"
    return {entry.task: entry for entry in across_windows(here, found, now)}, None


def across_windows(
    here: Here, found: tuple[listing.Listed, ...], now: datetime
) -> tuple[listing.Listed, ...]:
    """`found`, with each session the command's window does not hold marked by whether another
    open window of this Mac's own sessions holds it while it carries its task there
    (`Listed.elsewhere`): the board's server reads one window only. The windows are read once,
    and only for such a session."""
    if all(entry.live for entry in found):
        return found
    grounds = here.ports.terminal.everywhere()
    return tuple(
        entry
        if entry.live
        else msgspec.structs.replace(entry, elsewhere=held_of(entry, grounds, now))
        for entry in found
    )


def held_of(
    entry: listing.Listed, grounds: Mapping[str, Foreground] | Unreadable, now: datetime
) -> bool | None:
    """Whether a window of `grounds`, the main panes' programs of every open window, holds the
    session of `entry` while it carries its task at `now`; None when the windows did not read."""
    if isinstance(grounds, Unreadable):
        return None
    held = {key.upper(): words for key, words in grounds.items()}
    key = entry.session.upper()
    if key not in held:
        return False
    return agents.live(held[key], listed=True, opened=entry.since, now=now)


def for_record(
    here: Here, record: Record, shown: Listed | None, now: datetime, *, demo: bool
) -> Session | None:
    """The session from the terminal at `now`, or from the recorded acts for demo data."""
    slug = record.task.slug
    if demo:
        return demo_session(record, log.read(here.folder(slug)))
    return session_of(
        None if shown is None else shown.get(slug),
        record.task.opened,
        here.caller,
        known=shown is not None,
        now=now,
    )


def session_of(
    entry: listing.Listed | None,
    opened: datetime,
    caller: str | None,
    *,
    known: bool,
    now: datetime,
) -> Session | None:
    """No facts when the terminal could not say, and no turn for the session that asks."""
    if not known:
        return None
    if entry is None:
        return Session(live=False, since=opened, gone=True)
    live = agent_is_live(listed=entry.live, agent=entry.agent)
    return Session(
        live=live,
        since=entry.since,
        gone=gone_of(entry, now),
        unanswered=live and entry.unanswered,
        working=entry.turn == "runs" and not log.same(entry.session, caller),
        signs=entry.signs,
        sign=entry.sign,
        shell=entry.shell,
        ended=entry.ended,
        waits=entry.waits,
        next_try=entry.next_try,
        wake_unread_in=entry.name if entry.wake_unread else None,
    )


def agent_is_live(*, listed: bool, agent: bool | None) -> bool:
    """A live task session has a listed pane and a running agent."""
    return listed and agent is True


def gone_of(entry: listing.Listed, now: datetime) -> bool:
    """Whether Lem no longer counts the listed session `entry` as its task's carrier at `now`,
    the inverse of `agents.live` in every open window: no window holds its pane, or no agent
    runs in it once it opened `agents.STARTING` seconds ago. A pane the terminal does not
    draw, and one outside the command's window while the windows did not read, is not gone."""
    if not entry.live:
        return entry.elsewhere is False
    started = (now - entry.since).total_seconds() >= agents.STARTING
    return entry.agent is False and started


def stop_of(here: Here, record: Record, session: Session | None) -> Stop | None:
    """The guard's stop that stands over a task it watches whose session lives, else None: a
    stopped session that is gone from the terminal is a task with no session instead."""
    task = record.task
    if not guard_rule.watched(task) or session is None or not session.live:
        return None
    line = guard_look.timeline(record, log.kept(here.folder(task.slug)))
    place = line.stop_stands()
    if place is None:
        return None
    event = line.events[place]
    return Stop(at=event.at, unread=event.unread, restarted=guard_rule.restarted(line))


def turned(here: Here, record: Record) -> bool:
    """Whether the board's server gave the queued task of `record` its turn, from the acts of
    its folder; a task that is not queued reads none."""
    if record.task.status != "queued":
        return False
    return turned_of(record, log.kept(here.folder(record.task.slug)))


def turned_of(record: Record, acts: tuple[Act, ...]) -> bool:
    """Whether the board's server gave the queued task of `record` its turn, by `acts`, Lem's
    acts on its sessions (`need.turned`)."""
    if record.task.status != "queued":
        return False
    reached = (act for act in acts if isinstance(act, Open | Wake))
    return need.turned(record.task, ((act.why, act.at) for act in reached))
