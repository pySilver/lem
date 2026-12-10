"""The move's step in one workspace's pass of the Inbox turn, on the real ports: the Inbox through
the pass's own call (`client.Inbox`, `asks_port.ServerInbox`), read only at its first need; this
Mac's agterm, which tells whether another Mac presents a task's session; the wake of a session;
and the server's log (`moves.py`; `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`,
task 3, criteria 8 and 9).

The step has its own time for its calls (`effects.deadline`, one look's `door.SECONDS`), as the
weekly digest and the owner's notes have (`before.py`), so the look after it spends none of it.
Each move is one line of the server's log (`serve.log` in Lem's home folder). Each problem of a
task is a line the board shows at each pass while it lasts, and the log has it once for each
change of its words, as the board's own problems (`board/duties/context.py`, `shown`): a move the
Inbox cannot take for a night writes one line, not one every 10 seconds.
"""

import logging
from dataclasses import dataclass, field
from functools import partial
from typing import TYPE_CHECKING

import httpx

from lem.addons.inbox import asks_port, client, door, effects, moves
from lem.addons.inbox.replies import wake
from lem.app.sessions import log
from lem.ports.mac import Unread

if TYPE_CHECKING:
    from lem.addons.inbox.away_read import Away
    from lem.app.owner.looking import Looked
    from lem.app.sessions.here import Here
    from lem.ports.mac import Presence
    from lem.store.places import Workspace

LOGGER = logging.getLogger(__name__)
# The read of the Mac, under the key of the log's memory that no state folder takes.
MAC = "the Mac"


@dataclass(slots=True)
class Said:
    """The problem lines of each key, by task, that this process's log has."""

    lines: dict[str, dict[str, str]] = field(default_factory=dict)

    def fresh(self, key: str, lines: dict[str, str]) -> tuple[str, ...]:
        """Keep `lines` as the lines of `key` now; those the log does not have yet."""
        before = self.lines.get(key, {})
        self.lines[key] = lines
        changed = lines.items() - before.items()
        return tuple(line for _, line in changed)


SAID = Said()


@dataclass(slots=True, kw_only=True)
class Served:
    """The Inbox of one pass, read at its first need: the port through the pass's own call, and
    why the Inbox does not run, None while it runs."""

    called: Here
    http: httpx.Client
    until: float
    found: moves.Served | None = None

    def __call__(self) -> moves.Served:
        """The port and why the Inbox does not run, from one status read for the pass."""
        if self.found is None:
            opened = door.status()
            service = client.Inbox(
                opened=opened,
                cwd=self.called.where.checkout,
                http=self.http,
                until=self.until,
            )
            why = None if opened.running else not_running(opened.why, opened.said)
            self.found = (asks_port.bound(self.called, service), why)
        return self.found


def not_running(why: str | None, said: str) -> str:
    """Why the Inbox takes no move, from its status."""
    words = " ".join(said.split())
    named = why or "no status"
    tail = f": {words}" if words else ""
    return f"the owner's Inbox does not run ({named}){tail}"


def shown_here(called: Here, slug: str) -> bool:
    """Whether this Mac shows the live session of the task `slug`: agterm knows the session, and
    no other Mac presents it."""
    newest = log.newest_open(log.read(called.folder(slug)))
    if newest is None:
        return False
    return not called.ports.terminal.presented(newest.session)


def step(
    called: Here,
    seen: Looked,
    link: str | None,
    transport: httpx.BaseTransport | None = None,
    *,
    away: Away,
) -> str | None:
    """Move the talks of the workspace `called` binds whose owner is away at the pass's moment
    (`away.now`), as `moves.py` says, through the Inbox at `transport`, with `link` the
    workspace's address on the owner's tailnet; the pass's problem line, None with none."""
    looks = tuple(filter(moves.wanted, seen.looks))
    if not looks:
        return logged(called.where, {})
    with httpx.Client(
        transport=transport, timeout=door.SECONDS, trust_env=False
    ) as http:
        mover = mover_of(called, http, link, away)
        moves.passed(mover, looks)
    return said(called.where, mover)


def mover_of(
    called: Here, http: httpx.Client, link: str | None, away: Away
) -> moves.Mover:
    """The pass of the move at the workspace `called` binds, with the pass's own time for its
    calls through `http`."""
    until = effects.deadline()
    return moves.Mover(
        state=called.where.state,
        now=away.now,
        space=link,
        mac=away,
        inbox=Served(called=called, http=http, until=until),
        shown=partial(shown_here, called),
        wake=partial(wake, called, away.now),
        until=until,
    )


def said(where: Workspace, mover: moves.Mover) -> str | None:
    """Write the log's line of each move of `mover` at the workspace `where`, and of a failed
    read of the Mac; the pass's problem line."""
    name = where.checkout.name
    for line in mover.moved:
        LOGGER.warning("lem serve: %s: %s", name, line)
    unread(mover.mac.read)
    return logged(where, joined(mover.problems))


def joined(problems: dict[str, list[str]]) -> dict[str, str]:
    """The problem lines of each task as one line."""
    return {slug: "; ".join(lines) for slug, lines in problems.items()}


def logged(where: Workspace, problems: dict[str, str]) -> str | None:
    """Write each problem line of the workspace `where` that the log does not have yet; the
    pass's problem line, the lines of every task joined, None with none."""
    name = where.checkout.name
    for line in SAID.fresh(str(where.state), problems):
        LOGGER.warning("lem serve: %s: %s", name, line)
    return "; ".join(problems.values()) or None


def unread(read: Presence | Unread | None) -> None:
    """Write why the Mac's read failed, once for each change of its words; a read that did not
    fail forgets it, and a pass that read nothing keeps what the log has."""
    if read is None:
        return
    lines = (
        {MAC: f"the read of the Mac failed: {read.why}"}
        if isinstance(read, Unread)
        else {}
    )
    for line in SAID.fresh(MAC, lines):
        LOGGER.warning("lem serve: %s", line)
