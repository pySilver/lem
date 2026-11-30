"""The life of the board server: its facts in `serve.json` while it runs, and beside it its
loops (`turns.py`), none of whose failures ends it: the duties, the watcher of the board's
notifications, the watch that keeps each workspace's board (`pages/observations.py`), the look at
its own install (`handover.py`), and the Inbox's when it is on.
"""

from contextlib import asynccontextmanager
from functools import partial
from typing import TYPE_CHECKING

import anyio

from lem.board import facts as server_facts
from lem.board import handover, serve_file, turns, update
from lem.board.duties import runner

if TYPE_CHECKING:
    from collections.abc import AsyncIterator
    from pathlib import Path

    from starlette.applications import Starlette
    from starlette.types import StatelessLifespan


@asynccontextmanager
async def lived(
    app: Starlette,
    *,
    facts: server_facts.Facts,
    home: Path,
    watches: tuple[turns.Turn, ...],
) -> AsyncIterator[None]:
    """The server's life: its facts in `serve.json` and its release in the update record,
    its event loop in the app's state (`loop`, where a loop's step in its worker thread starts
    the looks at the joined computers), its loops while it runs; at the stop each ends, then
    the looks that still run, and the file goes."""
    recorded(home, facts)
    app.state.loop = anyio.lowlevel.current_token()
    stopping = anyio.Event()
    async with anyio.create_task_group() as group:
        for turn in turns_of(app, home, watches):
            group.start_soon(turns.kept_up, turn, stopping)
        try:
            yield
        finally:
            stopping.set()
    await stopped(app)
    serve_file.remove(home, facts.pid)


def turns_of(
    app: Starlette, home: Path, watches: tuple[turns.Turn, ...]
) -> list[turns.Turn]:
    """The loops of the server's life, with the app's own `watches` (the watcher of the
    notifications and the watch of the boards); the look at its install is the app's, whose
    answer says why it was replaced."""
    looks = handover.watching(home)
    app.state.handover = looks
    found = [runner.turn(home), *watches, handover.turn(looks)]
    inbox = getattr(app.state, "inbox_turn", None)
    if inbox is not None:
        found.append(inbox)
    return found


def recorded(home: Path, facts: server_facts.Facts) -> None:
    """Write the facts of the server that starts, and record its release, before it serves."""
    serve_file.write(home, facts)
    update.at_start(home, facts.install.version)


async def stopped(app: Starlette) -> None:
    """Cancel the looks at the joined computers that still run once the watch ended."""
    registry = getattr(app.state, "peer_registry", None)
    if registry is not None:
        await registry.stop()


def lifespan(
    facts: server_facts.Facts, home: Path, watches: tuple[turns.Turn, ...]
) -> StatelessLifespan[Starlette]:
    """The life of the server `facts` of Lem's home folder `home`, with the app's loops
    `watches`."""
    return partial(lived, facts=facts, home=home, watches=watches)
