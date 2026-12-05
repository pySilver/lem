"""`/api/busy`: the owner's word on this machine, "busy" or "back", which a joined board reads at
each look and sends its own to (`busy_word.py`).

`GET` answers this machine's word, or `null` with none: a read, which passes the door as every
read of the board does. `POST` takes a joined board's word when it is newer than this machine's,
as `lem owner busy` or `lem owner back` takes it here, sweeps again when it is the same "busy"
(`busy_take.py`), and answers the word in force after it.
Only the door takes a word: a joined board reaches this one there, where the owner's Tailscale
login was checked, and a change from a web page of another site was refused (`board/door.py`).
On the main listener the owner types `lem owner busy` instead.
"""

from http import HTTPStatus
from typing import TYPE_CHECKING

import msgspec
from starlette.concurrency import run_in_threadpool
from starlette.responses import PlainTextResponse, Response
from starlette.routing import Route

from lem.addons.peers import busy_take, busy_word
from lem.board import listener
from lem.records.busy import Busy
from lem.store import busy

if TYPE_CHECKING:
    from starlette.requests import Request

# The most a word's body may hold: "busy", its moment and a machine name of 19 characters took
# 75 bytes (msgspec's encoding of `Busy`, 2026-12-05).
WORD_CAP = 4096
ONLY_DOOR = (
    "A joined machine sends the owner's word through the door; on this Mac the owner types "
    "lem owner busy or lem owner back."
)


def answered(word: Busy | None) -> Response:
    """The word `word` as JSON, `null` with none."""
    return Response(msgspec.json.encode(word), media_type=busy_word.JSON)


async def endpoint(request: Request) -> Response:
    """This machine's word for a read; for a POST, the joined board's word taken."""
    if request.method == "POST":
        return await heard(request)
    word = await run_in_threadpool(busy.read, request.app.state.home)
    return answered(word)


async def heard(request: Request) -> Response:
    """Take the word a joined board sent through the door, when it is newer than this
    machine's, or sweep again on the same "busy"; the word in force after it."""
    if not listener.at_door(request):
        return PlainTextResponse(ONLY_DOOR, status_code=HTTPStatus.FORBIDDEN)
    body = await body_of(request)
    if body is None:
        return PlainTextResponse(
            "The owner's word is longer than a word.",
            status_code=HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
        )
    try:
        word = msgspec.json.decode(body, type=Busy)
    except msgspec.DecodeError as error:
        return PlainTextResponse(
            f"The body is no word of the owner's: {error}",
            status_code=HTTPStatus.BAD_REQUEST,
        )
    state = request.app.state
    await run_in_threadpool(busy_take.by_state, state, word)
    return answered(await run_in_threadpool(busy.read, state.home))


async def body_of(request: Request) -> bytes | None:
    """The body of `request`, read to `WORD_CAP` at most; None when it is longer."""
    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body) > WORD_CAP:
            return None
    return bytes(body)


ROUTE = Route(busy_word.PATH, endpoint, methods=("GET", "HEAD", "POST"))
