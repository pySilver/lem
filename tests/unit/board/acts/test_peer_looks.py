"""A joined computer that does not answer never holds a request: a whole page and the page of
every workspace show the peer's last answer and ask it nothing, and the look the watch starts
at a tick still waits on the peer when the page has come back."""

import asyncio
import time
from typing import TYPE_CHECKING, cast

import anyio
import httpx

from lem.addons.peers import look, registry, table
from lem.addons.peers.rows import Row
from unit.board.acts.conftest import ORIGIN
from unit.board.pages.markup import Node, Parsed

if TYPE_CHECKING:
    from starlette.applications import Starlette

    from unit.board.acts.conftest import Board

PEER = "desk"
PORT = 19037
# The peer last answered two minutes before the case, so its rows say so.
LAST_ANSWER_SECONDS = 120
# A bound on the wait for the watch's look to reach the peer, so that a broken case fails.
REACHED_SECONDS = 10


class Silent(httpx.AsyncBaseTransport):
    """A peer whose port takes the connection and never answers, until the case lets it go:
    each request it was asked, whether one reached it, and the hold it waits on."""

    def __init__(self) -> None:
        self.asked: list[str] = []
        self.reached = asyncio.Event()
        self.hold = asyncio.Event()

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        self.asked.append(request.url.path)
        self.reached.set()
        await self.hold.wait()
        return httpx.Response(200, json=[])


async def address(host: str, port: int) -> str:
    assert (host, port) == (PEER, PORT)
    return f"https://{host}.test.invalid:{port}"


def app_of(board: Board) -> Starlette:
    return cast("Starlette", board.client.app)


def joined(board: Board, silent: Silent) -> registry.Registry:
    """The board joined to `desk`, whose last answer listed `lem` two minutes ago and whose
    next look is due."""
    table.change(board.home, PEER, PORT)
    peers = registry.Registry(
        home=board.home, own=app_of(board).state.facts.host, address=address
    )
    peers.transport = silent
    peer = peers.reload()[PEER]
    answered = (int(time.time()) - LAST_ANSWER_SECONDS) * 1000
    peer.seen = look.Seen(
        reachable=True,
        rows=(
            Row(
                name="lem",
                host=PEER,
                url=f"/{PEER}/lem/",
                waits=1,
                building=0,
                checks=0,
            ),
        ),
        answered=answered,
        said="",
    )
    assert peer.due()
    app_of(board).state.peer_registry = peers
    return peers


def client_of(board: Board) -> httpx.AsyncClient:
    transport = httpx.ASGITransport(app=app_of(board), client=("127.0.0.1", 50000))
    return httpx.AsyncClient(transport=transport, base_url=ORIGIN)


def sign_of(page: str) -> Node:
    """The sign of the peer's row: when it last answered."""
    found = [
        part
        for part in Parsed(page).root.all(tag="small")
        if "data-answered" in part.attrs
    ]
    assert len(found) == 1, page
    return found[0]


def test_a_page_and_the_workspaces_page_ask_a_silent_peer_nothing_and_show_its_last_answer(
    board: Board,
) -> None:
    silent = Silent()

    async def run() -> tuple[str, str]:
        peers = joined(board, silent)
        async with client_of(board) as client:
            page = await client.get(f"{board.base}/")
            index = await client.get("/")
        assert page.status_code == index.status_code == 200, index.text
        assert silent.asked == []
        assert not peers.pending
        return page.text, index.text

    page, index = asyncio.run(run())
    for shown in (page, index):
        assert f'href="/{PEER}/lem/"' in shown
        sign = sign_of(shown)
        assert "hidden" not in sign.attrs
        assert sign.words().startswith("last answer 2m ")


def test_a_request_ends_while_the_look_the_watch_started_at_a_silent_peer_still_waits(
    board: Board,
) -> None:
    silent = Silent()
    state = app_of(board).state

    async def run() -> None:
        peers = joined(board, silent)
        state.loop = anyio.lowlevel.current_token()
        await anyio.to_thread.run_sync(state.boards.tick)
        await asyncio.wait_for(silent.reached.wait(), REACHED_SECONDS)
        async with client_of(board) as client:
            page = await client.get(f"{board.base}/")
            index = await client.get("/")
        assert page.status_code == index.status_code == 200
        assert silent.asked == [look.WORKSPACES_PATH]
        assert not silent.hold.is_set() and set(peers.pending) == {PEER}
        silent.hold.set()
        await asyncio.gather(*peers.pending.values())
        assert peers.known[PEER].seen.rows == ()

    asyncio.run(run())


def test_a_tick_starts_no_look_in_a_board_with_no_life(board: Board) -> None:
    silent = Silent()
    joined(board, silent)
    app_of(board).state.boards.tick()
    assert silent.asked == []
