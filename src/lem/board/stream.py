"""The workspace's version and the SSE stream that sends its tab each change. The version is the
one of the board the server keeps (`pages/observations.py`), so a poll of the stream reads memory,
and of the open task its own files' stamps and its branch's tip (`pages/stamps.py`), while the
watch reads the workspace.

A stream whose open names its tab's address (`at=`) draws that page from the kept board at the
open, which is the first draw it sent, and at each change draws it again and sends a Turbo
Stream `replace` with `method="morph"` for each part that changed (`pages/parts.py`), with no
fetch of the page. The page's own `refresh` stays for a tab that may have missed a change: one
whose open says `since=`, or names a `rendered=` token that is not the kept board's version (the
page's token and the open panel's, which differ when a click drew the panel at a newer version
than the cards), one whose open drew a watched file or a line of the server's memory that
moved after the version was read (the open's draw reads them itself, so it may hold a change
the tab's page lacks), and one whose parts do not compare. While its last draw is not settled
so, the stream draws the page again at each poll, since that change may go again before any
version moves. A stream with no address sends a `refresh` at each change."""

from functools import partial
from typing import TYPE_CHECKING

import anyio
from sse_starlette import EventSourceResponse, ServerSentEvent
from starlette.responses import Response

from lem.board.pages import address, parts, place, stamps

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, Callable, Sequence

    from starlette.requests import Request

    from lem.board import watched

    type Look = Callable[[], watched.ViewStamp]

TICK_SECONDS = 0.5
PING_SECONDS = 10
REFRESH = parts.REFRESH
EVENTS = "text/event-stream"


def owes(*, rendered: str | None, missed: bool, told: str) -> bool:
    """Whether the page could have missed a change."""
    return missed or bool(rendered and rendered != told)


def behind(rendered: Sequence[str], told: watched.ViewStamp) -> bool:
    """Whether a token the page shows is not the version now: a panel's token names its task's
    files too (`watched.ViewStamp.rendered`), the page's the version alone."""
    return any(
        owes(
            rendered=token,
            missed=False,
            told=told.rendered if "." in token else told.version,
        )
        for token in rendered
    )


def refresh(told: str) -> ServerSentEvent:
    """One Turbo refresh, with the version as its event ID."""
    return ServerSentEvent(data=REFRESH, id=told)


def pinged() -> ServerSentEvent:
    """The sign of life of a quiet stream."""
    return ServerSentEvent(event="ping", data="ping")


async def refreshed(
    look: Look, *, rendered: str | Sequence[str] | None, missed: bool
) -> AsyncGenerator[ServerSentEvent]:
    """Compare the workspace version on open, and all watched stamps after a poll."""
    told = await anyio.to_thread.run_sync(look)
    shown = (rendered,) if isinstance(rendered, str) else tuple(rendered or ())
    if missed or behind(shown, told):
        yield refresh(told.version)
    while True:
        await anyio.sleep(TICK_SECONDS)
        now = await anyio.to_thread.run_sync(look)
        if now != told:
            told = now
            yield refresh(now.version)


async def pushing(
    page: address.Address, *, rendered: Sequence[str], missed: bool
) -> AsyncGenerator[ServerSentEvent]:
    """Draw the tab's page at the open, and after each poll that finds a change, send the parts
    of it that changed since the draw sent before. The open's draw stands for the tab's page
    only when it is settled, that is, nothing it read moved after its stamp was read: a draw
    reads the files and the server's memory itself, so a change may be in the open's draw and
    not in the tab, and the tab takes the refresh."""
    told = await anyio.to_thread.run_sync(page.seen)
    if missed or behind(rendered, told.stamp) or not told.settled:
        yield refresh(told.stamp.version)
    while True:
        await anyio.sleep(TICK_SECONDS)
        now = await anyio.to_thread.run_sync(page.seen, told)
        sent = "" if now is told else parts.change(told.drawn, now.drawn)
        told = now
        if sent:
            yield ServerSentEvent(data=sent, id=now.stamp.version)


async def endpoint(request: Request) -> Response:
    """The stream of this workspace, or its headers for HEAD."""
    space = place.workspace(request)
    if request.method == "HEAD":
        return Response(media_type=EVENTS)
    query = request.query_params
    missed = "since" in query or "last-event-id" in request.headers
    rendered = tuple(token for token in query.getlist("rendered") if token)
    page = address.at(request, space, query.get("at"))
    return EventSourceResponse(
        refreshed(
            partial(stamps.shown, request, space.state, space),
            rendered=rendered,
            missed=missed,
        )
        if page is None
        else pushing(page, rendered=rendered, missed=missed),
        ping=PING_SECONDS,
        ping_message_factory=pinged,
        headers={"Cache-Control": "no-store"},
    )
