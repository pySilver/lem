"""The server's own addresses: who it is, its stop, and the workspaces as data.

`GET /api/server` says who serves, with the server's own header, and why its install was replaced
while it was. Only a program on this machine stops the server, on the main listener: the request
comes from the loopback address and carries no `Origin` and no `Sec-Fetch-Site`, one of which a
browser adds to each request of a web page, so that no page can stop it; at the door the stop is
no address (`serve.stop_refusal` on `main`). It is the one place each stop that Lem sends passes
(`lem serve ensure`, `lem serve restart`, `lem use`, `lem uninstall` and the server's own
hand-over), so it waits for the server's merges: while one runs it refuses the stop with 409 and
the merge's name, and once it accepts a stop the server starts no merge (`memory.Gate`).
`GET /api/workspaces` lists the workspaces with their counts (`counts.py`).
"""

from http import HTTPStatus
from typing import TYPE_CHECKING

import anyio
import msgspec
from starlette.responses import PlainTextResponse, Response

from lem.board import listener
from lem.board.duties.memory import MEMORY
from lem.board.facts import HEADER, MARK, Facts

if TYPE_CHECKING:
    from starlette.datastructures import State
    from starlette.requests import Request

JSON = "application/json"


async def server(request: Request) -> Response:
    """Who this server is, as JSON, with its own header."""
    body = msgspec.json.encode(facts_now(request.app.state))
    return Response(body, media_type=JSON, headers={HEADER: MARK})


def facts_now(state: State) -> Facts:
    """The server's facts, with why an update replaced its install while it is so."""
    looks = getattr(state, "handover", None)
    why = None if looks is None else looks.why
    return msgspec.structs.replace(state.facts, replaced=why)


def stop_refusal(request: Request) -> str | None:
    """None when the request may stop the server, else the line its 403 says."""
    if not listener.from_here(request):
        return (
            "Only a program on this machine stops the server: lem serve restart there."
        )
    if "origin" in request.headers or "sec-fetch-site" in request.headers:
        return "A web page does not stop the server: lem serve restart on this machine does."
    return None


async def stop(request: Request) -> Response:
    """End the server after this answer, when the request may and no merge of it runs."""
    if listener.at_door(request):
        return PlainTextResponse(
            "The door does not stop the server.",
            status_code=HTTPStatus.METHOD_NOT_ALLOWED,
        )
    refused = stop_refusal(request)
    if refused is not None:
        return PlainTextResponse(refused, status_code=HTTPStatus.FORBIDDEN)
    merging = MEMORY.stop_refusal()
    if merging is not None:
        return PlainTextResponse(merging, status_code=HTTPStatus.CONFLICT)
    request.app.state.stop()
    return PlainTextResponse("the board server stops")


async def spaces(request: Request) -> Response:
    """The workspaces of the machine's list as JSON, each with its counts."""
    state = request.app.state
    rows = await anyio.to_thread.run_sync(
        state.counts.rows, state.home, state.facts.host
    )
    listed = state.peer_spaces(request, rows)
    return Response(msgspec.json.encode(listed), media_type=JSON)
