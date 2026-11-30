"""The looks at the joined computers that the watch of the boards starts at each tick
(`board/pages/observations.py`, `Observations.tick`), on the server's event loop, so that a
request finds each peer's last answer and waits for none."""

from functools import partial
from typing import TYPE_CHECKING

import anyio

from lem.addons.peers import registry

if TYPE_CHECKING:
    from collections.abc import Callable

    from starlette.datastructures import State


def looks_of(state: State) -> Callable[[], None]:
    """The looks that the watch of the boards starts at each tick, for the board app whose
    state is `state`."""
    return partial(looked, state)


def looked(state: State) -> None:
    """Start each due look of the board's peers, from a tick of the watch in its worker
    thread, on the server's event loop (`loop`, which the server's life keeps), and wait for
    none. A board with no life (a test's own app) has no event loop to start them on, and
    starts none."""
    loop = getattr(state, "loop", None)
    if loop is not None:
        anyio.from_thread.run_sync(registry.of_state(state).due, token=loop)
