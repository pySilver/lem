"""The configured peers of one board server, and the last answer from each.

The watch of the boards (`board/pages/observations.py`, through `watch.py`) starts each due
look on the server's event loop (`Registry.due`), and a request shows each peer's last answer
and waits for none: with a peer whose port took the connection and never answered, a click
took a median of 995 ms while a request waited up to 0.6 s for fresh answers (task 1 of
docs/plans/2026-11-29-board-card-opens-at-once.md, this Mac, 2026-11-29). Every change of the
registry runs on the event loop. A look that reached a peer then keeps the newer of the owner's
words "busy" and "back" on the two machines (`busy_word.py`), when the registry has a take.
"""

import asyncio
from dataclasses import dataclass, field
from functools import partial
from typing import TYPE_CHECKING, cast

import httpx

from lem.addons.peers import busy_take, busy_word, look, rows, table, tailnet
from lem.addons.peers.address import Address
from lem.kernel.errors import Refusal
from lem.settings import places

if TYPE_CHECKING:
    from pathlib import Path

    from starlette.datastructures import State
    from starlette.requests import Request

# The stamp of a machine's file that cannot be read: it never equals the one kept.
UNREAD = ()


@dataclass(slots=True, kw_only=True)
class Registry:
    """A server's peer clients and their short-lived workspace cache, and the take of a peer's
    word of the owner's (none: the looks leave the words alone)."""

    home: Path
    own: str
    take: busy_take.Take | None = None
    address: look.Address = field(default_factory=Address)
    transport: httpx.AsyncBaseTransport | None = None
    known: dict[str, look.Peer] = field(default_factory=dict)
    pending: dict[str, asyncio.Task[None]] = field(default_factory=dict)
    trouble: str | None = None
    stamp: tuple[int, ...] | None = None

    def reload(self) -> dict[str, look.Peer]:
        """Reload the machine table when its file changed, and keep states whose names and
        ports did not change; each request to the board and each tick of the watch asks."""
        stamp = stamp_of(places.path_of(places.Scope.machine, self.home))
        if stamp != UNREAD and stamp == self.stamp:
            return {} if self.trouble else self.known
        self.stamp = stamp
        try:
            listed = table.read(self.home)
        except Refusal as error:
            self.trouble = error.why
            return {}
        self.trouble = None
        self.known = {
            name: kept(self.known.get(name), name, port)
            for name, port in listed.items()
            if name != self.own and name not in tailnet.RESERVED
        }
        return self.known

    def spaces(self, own: tuple[rows.Row, ...]) -> tuple[rows.Row, ...]:
        """Each peer's last answer beside this board's own rows, sorted; it asks no peer and
        waits for none."""
        peers = self.reload()
        remote = tuple(row for peer in peers.values() for row in peer.shown())
        return rows.with_own(remote, own, self.own)

    def due(self) -> tuple[asyncio.Task[None], ...]:
        """Start a look of each peer whose last look ended `look.LIST_FRESH` ago and none
        runs, and wait for none: the looks the watch starts at each tick."""
        started: list[asyncio.Task[None]] = []
        for peer in self.reload().values():
            if peer.due() and peer.name not in self.pending:
                task = asyncio.create_task(self.refresh(peer))
                task.add_done_callback(partial(self.completed, peer.name))
                self.pending[peer.name] = task
                started.append(task)
        return tuple(started)

    async def refresh(self, peer: look.Peer) -> None:
        """Each background look owns its HTTP client; a look that reached the peer keeps the
        newer of the two words of the owner's."""
        async with self.client(look.LIST_TIMEOUT) as client:
            await peer.refresh(self.address, client)
            if peer.seen.reachable and self.take is not None:
                words = (self.home, self.take)
                await busy_word.settled(self.address, peer, client, words)

    def completed(self, name: str, task: asyncio.Task[None]) -> None:
        """Release the pending row and report an unexpected task failure."""
        self.pending.pop(name, None)
        error = None if task.cancelled() else task.exception()
        if error is not None:
            peer = self.known.get(name)
            if peer:
                peer.failed(look.said_of(error))

    async def stop(self) -> None:
        """Cancel and await the remaining looks when the server stops."""
        pending = tuple(self.pending.values())
        for task in pending:
            task.cancel()
        await asyncio.gather(*pending, return_exceptions=True)

    def client(self, timeout: float | httpx.Timeout) -> httpx.AsyncClient:
        """Use the tailnet directly, with certificate checks enabled."""
        return httpx.AsyncClient(
            transport=self.transport, timeout=timeout, trust_env=False
        )


def kept(old: look.Peer | None, name: str, port: int) -> look.Peer:
    """A changed port needs a new answer."""
    if old is not None and old.port == port:
        return old
    return look.Peer(name, port)


def stamp_of(path: Path) -> tuple[int, ...]:
    """The file's inode, time of change and size, which a write of the table changes."""
    try:
        found = path.stat()
    except OSError:
        return UNREAD
    return (found.st_ino, found.st_mtime_ns, found.st_size)


def held(request: Request) -> Registry:
    """The registry of the request's board app, made on its first peer-related request."""
    return of_state(request.app.state)


def of_state(state: State) -> Registry:
    """The registry of a board app, made at its first use."""
    if not hasattr(state, "peer_registry"):
        take = partial(busy_take.by_state, state)
        state.peer_registry = Registry(home=state.home, own=state.facts.host, take=take)
    return cast("Registry", state.peer_registry)
