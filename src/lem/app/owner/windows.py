"""Whether another open window of this Mac's own sessions holds a task's session while it carries
its task there (`Listed.elsewhere`): the board's server reads the sessions of one window only
(`AgtermSessions.listing`).

The windows are read only for a session that window does not hold, of an answered task whose
pick the board's server may take (`ended_take.waits`), and each read at most once for the look.
The program read is the one in the pane the session's open names, as the command's window reads
it (`seen.side_of`): by the open's stable token (`Terminal.held`), which a here open records,
else in the main pane (`Terminal.everywhere`). A read that failed, and a pane Lem cannot tell,
give None.
"""

from dataclasses import dataclass
from functools import cache
from typing import TYPE_CHECKING

import msgspec

from lem.app.asks import ended_take
from lem.app.owner import line_looks
from lem.app.sessions import agents, log
from lem.ports.terminal import LEFT, Unreadable

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from datetime import datetime

    from lem.app.sessions.acts import Open
    from lem.app.sessions.here import Here
    from lem.app.sessions.listing import Listed
    from lem.ports.terminal import Foreground, Held
    from lem.records.record import Record

# Whether a window holds the session, and the program in the pane of its open there; None when
# Lem cannot tell.
type Found = tuple[bool, Foreground] | None


@dataclass(frozen=True, slots=True)
class Reads:
    """The two reads of every window, each made at its first call and kept: the program in
    each session's main pane, and each session with the program in each pane by its token."""

    mains: Callable[[], Mapping[str, Foreground] | Unreadable]
    held: Callable[[], tuple[Held, ...] | Unreadable]


def across(
    here: Here,
    found: tuple[Listed, ...],
    records: tuple[Record, ...],
    now: datetime,
) -> tuple[Listed, ...]:
    """`found`, with each entry the check needs (`needs`) marked by whether another window
    holds its session while it carries its task there; no window is read for none."""
    takes = filter(ended_take.waits, records)
    waiting = frozenset(one.task.slug for one in takes)
    if not any(needs(entry, waiting) for entry in found):
        return found
    terminal = here.ports.terminal
    reads = Reads(mains=cache(terminal.everywhere), held=cache(terminal.held))
    return tuple(
        msgspec.structs.replace(entry, elsewhere=held_of(here, entry, reads, now))
        if needs(entry, waiting)
        else entry
        for entry in found
    )


def needs(entry: Listed, waiting: frozenset[str]) -> bool:
    """Whether the session of `entry` is one the command's window does not hold, of a task
    of `waiting`, whose pick the board's server may take."""
    return not entry.live and entry.task in waiting


def held_of(here: Here, entry: Listed, reads: Reads, now: datetime) -> bool | None:
    """Whether a window holds the session of `entry` with an agent that carries its task at
    `now` in the pane its open names; None when Lem cannot tell."""
    opened = log.carrier(log.kept(here.folder(entry.task)))
    if opened is None or not log.same(opened.session, entry.session):
        return None
    found = program_of(opened, reads)
    if found is None:
        return None
    listed, ground = found
    return listed and agents.live(ground, listed=True, opened=entry.since, now=now)


def program_of(opened: Open, reads: Reads) -> Found:
    """The program in the pane of the session `opened` in any window: the pane of its stable
    token when it names one, else its main pane; None for a right pane it names no token of."""
    if opened.pane_id is not None:
        return by_token(opened.session, opened.pane_id, reads.held())
    if opened.pane != LEFT:
        return None
    return in_main(opened.session, reads.mains())


def in_main(session: str, grounds: Mapping[str, Foreground] | Unreadable) -> Found:
    """The program in the main pane of `session` by `grounds`; None when they did not read."""
    if isinstance(grounds, Unreadable):
        return None
    held = {key.upper(): words for key, words in grounds.items()}
    key = session.upper()
    return key in held, held.get(key)


def by_token(session: str, token: str, found: tuple[Held, ...] | Unreadable) -> Found:
    """The program in the pane of `session` that holds `token` by `found`; None when they did
    not read, or when no pane of the session holds the token."""
    if isinstance(found, Unreadable):
        return None
    held = line_looks.keyed(found).get(session.upper())
    if held is None:
        return False, None
    if token not in held.tokens:
        return None
    return True, held.tokens[token]
