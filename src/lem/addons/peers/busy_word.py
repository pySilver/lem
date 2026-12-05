"""The owner's "busy" and "back" between joined machines
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 9, task 4; decision 7 of
the plan: the joined machines meet in the look that already runs).

Each look of a joined machine that reached it (`registry.Registry.refresh`) reads that machine's
word at `GET /api/busy` and keeps the newer of the two by its moment: a newer word of the other
machine's is taken here (`busy_take.py`), and a newer word of this machine's goes there,
`POST /api/busy`, which takes it the same way (`busy_route.py`). The look runs from the machine
that joined the other, so a word said on either side reaches the other at the next look, and a
machine that slept takes the newer word when it answers again. A machine that does not answer
changes nothing until a later look, nor does one of a release with no such address (a 404 is no
word): the look of its workspaces goes on as before.
"""

import contextlib
from typing import TYPE_CHECKING

import anyio
import httpx
import msgspec

from lem.addons.peers import busy_take, look, requests
from lem.kernel.errors import Refusal
from lem.records.busy import Busy
from lem.store import busy

if TYPE_CHECKING:
    from pathlib import Path

PATH = "/api/busy"
JSON = "application/json"


async def word_of(base: str, client: httpx.AsyncClient) -> tuple[bool, Busy | None]:
    """Whether the joined board at `base` says a word, and its word: none when it answered
    with an error, as a release before this one, which has no such address, answers."""
    try:
        body = await look.raw(client, base + PATH)
    except httpx.HTTPStatusError:
        return False, None
    return True, look.decode(body, Busy | None)


async def exchanged(
    base: str, client: httpx.AsyncClient, home: Path, take: busy_take.Take
) -> None:
    """Keep the newer of this machine's word and the joined board's at `base`: take the
    other's here, or send this one there."""
    answered, theirs = await word_of(base, client)
    if not answered:
        return
    ours = await anyio.to_thread.run_sync(busy.read, home)
    if theirs is not None and busy_take.newer(theirs, ours):
        await anyio.to_thread.run_sync(take, theirs)
    elif busy_take.newer(ours, theirs):
        sent = msgspec.json.encode(ours)
        headers = {requests.HOP: "1", "Content-Type": JSON}
        await client.post(base + PATH, content=sent, headers=headers)


async def settled(
    address: look.Address,
    peer: look.Peer,
    client: httpx.AsyncClient,
    words: tuple[Path, busy_take.Take],
) -> None:
    """Keep the newer of the owner's words on this machine, of Lem's home folder and its take
    `words`, and on `peer`. A peer that does not answer, or answers with no word, and a take
    this machine refuses change nothing until a later look, which tries again."""
    home, take = words
    with contextlib.suppress(httpx.HTTPError, Refusal, ValueError):
        base = await address(peer.name, peer.port)
        await exchanged(base, client, home, take)
