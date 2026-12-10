"""The board's waits and its stream (rows C192 and C193 of area 12 of the merged list of
2026-12-08): each wait for the owner shows once on the waits view with the whole address of its
task and of its thread in the Inbox, and the stream sends a change, the part that changed, and a
ping on a quiet stream.

The waits view is asked of the board's own app over one workspace in the test's folder, with the
server's Inbox record written there. The stream's generators run with stand-ins for what they
poll, and the ping is read from one ASGI call of the board's stream route. Each read of a stream
runs under a bound of its own (`BOUND`), since a stream loops for ever: an event that never comes
ends the case red by that bound. The bound is a stop, not a measure of time."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

import anyio
import msgspec
from starlette.requests import Request

from fakes.records import MOMENT, record
from lem.board import stream, watched
from lem.board.pages import address, parts
from lem.board.views import inbox_read
from lem.records.holds import OwnerHold
from lem.store import places, tasks
from unit.board.pages.markup import Parsed
from unit.board.service.given import MAIN

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator
    from pathlib import Path

    import pytest
    from sse_starlette import ServerSentEvent
    from starlette.applications import Starlette
    from starlette.types import Message, Scope

    from unit.board.pages.markup import Node
    from unit.board.service.given import Board

ROOT = "/studio/shop"
ASKED = "export-notes"
QUIET = "read-notes"
# The thread of the Inbox that holds the message of the row "no session" of `ASKED`, at the
# Inbox's address on this Mac, which a page of this Mac links (`panel/inbox.py:inbox_of`).
THREAD = "th-export-notes"
HERE = "http://127.0.0.1:19432/"
TAILNET = "https://studio.example.ts.net:8443/"
INBOX = f"{HERE}#thread={THREAD}"
# The stop of each read of a stream, in seconds: never reached while the stream sends.
BOUND = 10
# The poll of the stream's generators and its ping, in seconds, set small for the case.
QUICK = 0.01
CARD = '<article id="card-{0}" data-part>{1}</article>'


def page_of(shaping: str) -> str:
    """A board page of two cards, the second one `shaping`, each a part."""
    cards = CARD.format("one", "queued") + CARD.format("two", shaping)
    return f'<main id="board" data-part>{cards}</main>'


def heard(state: Path) -> None:
    """The server's Inbox record: the Inbox runs, and it holds the message of the row "no
    session" of `ASKED` in the thread `THREAD`, and nothing of `QUIET`."""
    asked = inbox_read.Sent(key=f"session:{ASKED}", task=ASKED, kind="session")
    saved = inbox_read.Saved(
        door=inbox_read.Inbox(running=True, url=HERE, tailnet_url=TAILNET),
        entries=(
            inbox_read.Delivery(wait=asked, sent=inbox_read.Receipt(thread_id=THREAD)),
        ),
    )
    (state / inbox_read.INBOX).write_bytes(msgspec.json.encode(saved))


def links_of(row: Node) -> list[tuple[str, str]]:
    """Each link of a row of the waits view, by its class, and the session its verb opens."""
    found: list[tuple[str, str]] = []
    for link in row.all(tag="a"):
        found.append((str(link.attrs.get("class")), str(link.attrs.get("href"))))
        opens = link.attrs.get("data-agterm-to-param")
        if opens is not None:
            found.append(("opens", opens))
    return found


def wanted(slug: str, *, inbox: bool) -> list[tuple[str, str]]:
    """The links of a row of task `slug`: its verb and its title go to the task's own panel over
    the waits view, the verb opens the task's session, and the Inbox link, when `inbox`, goes to
    the thread of its message."""
    panel = f"{ROOT}/tasks/{slug}?in=waits"
    links = [
        ("wr-verb", panel),
        ("opens", f"{ROOT}/tasks/{slug}/session"),
        ("wr-task", panel),
    ]
    return [*links, ("inbox-link", INBOX)] if inbox else links


def test_each_wait_shows_once_with_the_whole_address_of_its_task_and_its_thread(
    board: Board,
) -> None:
    hold = OwnerHold(on="interview", since=MOMENT, line="The interview waits")
    for slug in (ASKED, QUIET):
        tasks.create(board.state, record(slug, status="shaping", hold=hold))
    heard(board.state)
    page = board.main().get(f"{ROOT}/waits")
    assert page.status_code == 200
    rows = Parsed(page.text).root.one(id_="waits-list").all(tag="article")
    shown = {str(row.attrs["id"]): links_of(row) for row in rows}
    assert len(rows) == len(shown), [row.attrs["id"] for row in rows]
    assert shown == {
        f"wait-session-{ASKED}": wanted(ASKED, inbox=True),
        f"wait-held-{ASKED}": wanted(ASKED, inbox=False),
        f"wait-session-{QUIET}": wanted(QUIET, inbox=False),
        f"wait-held-{QUIET}": wanted(QUIET, inbox=False),
    }


@dataclass(frozen=True, slots=True)
class Turning(address.Address):
    """A tab's page whose draws are `drawn_at`, one at each read, the last one from then on."""

    drawn_at: list[address.Seen]

    def seen(self, before: address.Seen | None = None) -> address.Seen:
        """The next draw of the page."""
        return self.drawn_at.pop(0) if len(self.drawn_at) > 1 else self.drawn_at[0]


def seen_at(version: str, shaping: str) -> address.Seen:
    """The page at `version`, its second card `shaping`, read whole."""
    stamp = watched.ViewStamp(version=version, watched="")
    return address.Seen(stamp=stamp, around="", drawn=parts.drawn(page_of(shaping)))


def turning(tmp_path: Path) -> Turning:
    """The tab of the board page, drawn first with its second card shaping, then building."""
    request = Request({"type": "http", "method": "GET", "headers": []})
    state = places.state_of(tmp_path)
    space = places.Workspace(checkout=tmp_path, lem=tmp_path / ".lem", state=state)
    draws = [seen_at("v1", "shaping"), seen_at("v2", "building")]
    return Turning(request=request, space=space, drawn_at=draws)


async def first(events: AsyncGenerator[ServerSentEvent]) -> ServerSentEvent:
    """The first event a stream sends, under the bound."""
    try:
        with anyio.fail_after(BOUND):
            return await anext(events)
    finally:
        await events.aclose()


def scope_of(path: str) -> Scope:
    """A GET of `path` from 127.0.0.1 to the main listener, with the board's own Host."""
    return {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": [(b"host", f"127.0.0.1:{MAIN}".encode())],
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", MAIN),
    }


async def first_sent(served: Starlette, path: str) -> bytes:
    """The first piece of body that a GET of `path` sends, under the bound: a client that stays
    and never disconnects, and the call ended once the piece came."""
    pieces: list[bytes] = []
    gone = anyio.Event()

    async def receive() -> Message:
        await gone.wait()
        return {"type": "http.disconnect"}

    with anyio.fail_after(BOUND):
        async with anyio.create_task_group() as group:

            async def send(message: Message) -> None:
                if message["type"] == "http.response.body" and message.get("body"):
                    pieces.append(message["body"])
                    group.cancel_scope.cancel()

            group.start_soon(served, scope_of(path), receive, send)
    return pieces[0]


def test_the_stream_sends_each_change_the_part_that_changed_and_a_ping_when_quiet(
    board: Board, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(stream, "TICK_SECONDS", QUICK)
    monkeypatch.setattr(stream, "PING_SECONDS", QUICK)
    versions = ["v1", "v2"]

    def look() -> watched.ViewStamp:
        version = versions.pop(0) if len(versions) > 1 else versions[0]
        return watched.ViewStamp(version=version, watched="")

    changed = anyio.run(first, stream.refreshed(look, rendered=None, missed=False))
    assert (changed.data, changed.id) == (stream.REFRESH, "v2")
    events = stream.pushing(turning(tmp_path), rendered=(), missed=False)
    pushed = anyio.run(first, events)
    part = CARD.format("two", "building")
    assert pushed.data == (
        '<turbo-stream action="replace" method="morph" target="card-two">'
        f"<template>{part}</template></turbo-stream>"
    )
    assert pushed.id == "v2"
    ping = anyio.run(first_sent, board.app, f"{ROOT}/stream").decode()
    assert ping.splitlines()[:2] == ["event: ping", "data: ping"], ping
