"""The looks at the joined computers that the server's watch starts, run to their end before a
case asks for a page: a request shows each peer's last answer and asks none itself."""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.addons.peers.registry import Registry


async def looked(peers: Registry) -> None:
    """Each due look of `peers`, started as a tick of the watch starts them, and awaited."""
    await asyncio.gather(*peers.due())


def answered(peers: Registry) -> None:
    """The due looks of `peers` run to their end on an event loop of their own, in a thread of
    its own, so that a case whose thread runs another loop (a browser's) can ask for them."""
    with ThreadPoolExecutor(max_workers=1) as pool:
        pool.submit(asyncio.run, looked(peers)).result()
