"""Two disposable board apps share one address through the production peer routes."""

import asyncio
import json
import os
import threading
from http import HTTPStatus
from types import SimpleNamespace
from typing import TYPE_CHECKING

import httpx
from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse, PlainTextResponse, RedirectResponse
from starlette.routing import Route

from fakes.peers import looked
from fakes.records import record
from fakes.repo import RealRepo, run_git
from lem.addons.peers import registry, requests, routes, rows, table
from lem.board import app, counts, facts, serving
from lem.board import workspaces as board_workspaces
from lem.board.pages import live, observations, provider, source
from lem.kernel import clock
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import AsyncIterator
    from pathlib import Path

    from starlette.requests import Request
    from starlette.responses import Response
    from starlette.types import Message

PORT = 19037
BETAS = (rows.Row(name="shop", host="beta", url="/beta/shop/", waits=4),)
ALPHAS = (rows.Row(name="app", host="alpha", url="/alpha/app/", waits=1),)


async def address(host: str, port: int) -> str:
    """Both apps run in process. A transport stands in for the tailnet."""
    assert (host, port) == ("beta", PORT)
    return "http://beta.invalid"


async def page(request: Request) -> Response:
    """Check the relay inputs and render the peer's actual kanban."""
    listed = routes.spaces(request, BETAS)
    assert [(row.host, row.name) for row in listed] == [
        ("beta", "shop"),
        ("alpha", "app"),
    ]
    assert request.headers[requests.HOP] == "1"
    assert request.headers["Cookie"] == "lem_board=wide"
    return await run_in_threadpool(source.endpoint, request)


async def workspaces(request: Request) -> JSONResponse:
    """The peer's workspace API uses the same add-on as its page."""
    listed = routes.spaces(request, request.app.state.peer_own_rows(request))
    return JSONResponse(
        [
            {"name": row.name, "host": row.host, "url": row.url, "waits": row.waits}
            for row in listed
        ]
    )


async def asset(request: Request) -> PlainTextResponse:
    return PlainTextResponse("beta asset")


async def redirect(request: Request) -> RedirectResponse:
    return RedirectResponse("/shop/", status_code=HTTPStatus.FOUND)


def board(
    home: Path, host: str, own: tuple[rows.Row, ...], *extras: Route
) -> Starlette:
    app = Starlette(
        routes=[*routes.ROUTES, Route("/api/workspaces", workspaces), *extras]
    )
    app.state.home = home
    app.state.facts = SimpleNamespace(
        host=host,
        door=None,
        install=facts.Install(version="0.99.0", package=__file__),
    )
    app.state.peer_own_rows = lambda request: own
    app.state.peer_spaces = routes.spaces
    app.state.memory_revision = live.revision
    app.state.page_inputs = provider.inputs
    app.state.environ = os.environ
    app.state.counts = counts.Counts()
    app.state.boards = observations.Observations(
        home=home, environ=os.environ, host=host, tally=app.state.counts
    )
    return app


def test_a_direct_page_explains_a_peer_table_that_does_not_read(tmp_path: Path) -> None:
    async def run() -> None:
        home = tmp_path / "alpha"
        table.change(home, "beta", PORT)
        (home / "machine.toml").write_text("[peers]\nbeta = -1\n")
        repo = RealRepo.init(
            tmp_path / "repo", {".lem/settings.toml": b'[branch]\nbase = "main"\n'}
        )
        shop = repo.checkout.rename(tmp_path / "shop")
        tasks.create(shop / ".lem/state", record("repair-export"))
        (home / board_workspaces.WORKSPACES).write_text(json.dumps([str(shop)]))
        url = "http://localhost"
        alpha = app.made(
            facts.Facts(
                pid=os.getpid(),
                port=PORT,
                url=url,
                host="studio",
                home=str(home),
                install=facts.Install(version="0.99.0", package=__file__),
                started=clock.now(),
            ),
            serving.Serving(
                home=home, environ=os.environ, listen="localhost", stop=lambda: None
            ),
        )
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=alpha, raise_app_exceptions=False),
            base_url=url,
        ) as client:
            page = await client.get("/studio/shop/")
            root = await client.get("/", follow_redirects=True)
        for response in (page, root):
            assert response.status_code == 200, response.text
            assert "machine.toml" in response.text and "$.peers" in response.text

    asyncio.run(run())


def test_a_forwarded_page_omits_the_local_peer_tables_last_error(
    tmp_path: Path,
) -> None:
    async def run() -> None:
        home = tmp_path / "alpha"
        table.change(home, "beta", PORT)
        (home / "machine.toml").write_text("[peers]\nbeta = -1\n")
        shop = tmp_path / "shop"
        shop.mkdir(parents=True)
        run_git(shop, "init", "--quiet", "--initial-branch=main")
        tasks.create(shop / ".lem/state", record("repair-export"))
        (shop / ".lem/state/demo").touch()
        alpha = board(
            home,
            "alpha",
            ALPHAS,
            Route("/", source.endpoint),
            Route("/{host}/{workspace}/", source.endpoint),
        )
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=alpha), base_url="http://alpha.invalid"
        ) as client:
            direct = await client.get("/")
            assert direct.status_code == 200 and "$.peers" in direct.text
            why = alpha.state.peer_registry.trouble
            (home / "machine.toml").write_text("[peers]\n")
            (home / board_workspaces.WORKSPACES).write_text(json.dumps([str(shop)]))
            forwarded = await client.get("/alpha/shop/", headers={requests.HOP: "1"})
            assert forwarded.status_code == 200 and "$.peers" not in forwarded.text
            assert 'id="card-repair-export"' in forwarded.text
            assert alpha.state.peer_registry.trouble == why

    asyncio.run(run())


def test_peer_pages_assets_union_and_loop_guard(tmp_path: Path) -> None:
    async def run() -> None:
        alpha_home = tmp_path / "alpha"
        beta_home = tmp_path / "beta"
        table.change(alpha_home, "beta", PORT)
        table.change(beta_home, "gamma", 19038)
        shop = tmp_path / "shop"
        shop.mkdir(parents=True)
        run_git(shop, "init", "--quiet", "--initial-branch=main")
        tasks.create(shop / ".lem/state", record("repair-export"))
        (shop / ".lem/state/demo").touch()
        (beta_home / board_workspaces.WORKSPACES).write_text(json.dumps([str(shop)]))
        beta = board(
            beta_home,
            "beta",
            BETAS,
            Route("/{host}/{workspace}/", page),
            Route("/beta/assets/test.css", asset),
            Route("/beta/redirect", redirect),
        )
        alpha = board(alpha_home, "alpha", ALPHAS)
        loop_thread = threading.get_ident()

        def own_rows(request: Request) -> tuple[rows.Row, ...]:
            if "peer" in request.path_params:
                assert threading.get_ident() != loop_thread
            return ALPHAS

        alpha.state.peer_own_rows = own_rows
        alpha.state.peer_registry = registry.Registry(
            home=alpha_home,
            own="alpha",
            address=address,
            transport=httpx.ASGITransport(app=beta),
        )
        await looked(alpha.state.peer_registry)
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=alpha), base_url="http://alpha.invalid"
        ) as client:
            listed = await client.get("/api/workspaces")
            assert [(row["host"], row["name"]) for row in listed.json()] == [
                ("beta", "shop"),
                ("alpha", "app"),
            ]
            seen = await client.get(
                "/beta/shop/", headers={"Cookie": "lem_board=wide; another=no"}
            )
            assert "text/html" in seen.headers["content-type"]
            assert " · Lem · beta/shop · " in seen.text
            assert '<span class="ws-host">beta</span>' in seen.text
            assert 'id="card-repair-export"' in seen.text
            # The relayed page only shows: no form, and no address of a new task.
            assert "<form" not in seen.text
            assert 'href="/alpha/app/"' in seen.text
            assert 'href="/beta/shop/new"' not in seen.text
            asset_body = await client.get("/beta/assets/test.css")
            assert asset_body.text == "beta asset"
            assert (await client.head("/beta/assets/test.css")).content == b""
            assert (await client.get("/beta/redirect")).headers[
                "location"
            ] == "/beta/shop/"
            assert (await client.post("/beta/shop/")).status_code == 405
            # The jump is this board's own act, refused here as no page of this board.
            assert (await client.post("/beta/shop/agterm/type")).status_code == 403
            assert (
                await client.get("/beta/shop/", headers={"Lem-Hop": "1"})
            ).status_code == 404
            hopped = await client.get("/api/workspaces", headers={"Lem-Hop": "1"})
            assert [row["host"] for row in hopped.json()] == ["alpha"]
            assert not hasattr(beta.state, "peer_registry")

    asyncio.run(run())


class Events(httpx.AsyncByteStream):
    """One upstream SSE event, then a silent connection until the client leaves."""

    def __init__(self) -> None:
        self.closed = asyncio.Event()

    async def __aiter__(self) -> AsyncIterator[bytes]:
        yield b"event: refresh\ndata: 2\n\n"
        await asyncio.Future()

    async def aclose(self) -> None:
        self.closed.set()


def test_relay_closes_a_silent_peer_stream_at_disconnect(tmp_path: Path) -> None:
    async def run() -> None:
        home = tmp_path / "alpha"
        table.change(home, "beta", PORT)
        alpha = board(home, "alpha", ALPHAS)
        events = Events()
        ready = asyncio.Event()

        def respond(request: httpx.Request) -> httpx.Response:
            if request.url.path == "/api/workspaces":
                return httpx.Response(
                    200, json=[{"name": "shop", "url": "/beta/shop/"}]
                )
            assert request.url.path == "/beta/shop/stream"
            return httpx.Response(
                200, headers={"Content-Type": "text/event-stream"}, stream=events
            )

        alpha.state.peer_registry = registry.Registry(
            home=home,
            own="alpha",
            address=address,
            transport=httpx.MockTransport(respond),
        )

        async def receive() -> Message:
            await ready.wait()
            return {"type": "http.disconnect"}

        async def send(message: Message) -> None:
            if b"event: refresh" in message.get("body", b""):
                ready.set()

        await asyncio.wait_for(
            alpha(
                {
                    "type": "http",
                    "asgi": {"version": "3.0", "spec_version": "2.4"},
                    "method": "GET",
                    "path": "/beta/shop/stream",
                    "root_path": "",
                    "query_string": b"",
                    "headers": [],
                    "scheme": "http",
                },
                receive,
                send,
            ),
            timeout=3,
        )
        assert ready.is_set() and events.closed.is_set()

    asyncio.run(run())


def test_join_survives_no_answer_and_the_entry_retains_a_peers_last_rows(
    tmp_path: Path,
) -> None:
    from lem.addons.peers import commands, look, tailnet

    async def run() -> None:
        home = tmp_path / "alpha"
        beta = board(tmp_path / "beta", "beta", BETAS)
        sleeping = True
        wire: list[str] = []

        async def upstream(request: httpx.Request) -> httpx.Response:
            wire.append(request.url.path)
            assert request.headers["Lem-Hop"] == "1"
            if sleeping:
                raise httpx.ConnectTimeout("the peer did not answer", request=request)
            if request.url.path == "/api/server":
                return httpx.Response(
                    200, json={"host": "beta", "install": {"version": "scratch"}}
                )
            return await httpx.ASGITransport(app=beta).handle_async_request(request)

        transport = httpx.MockTransport(upstream)
        space = tailnet.Status(
            own=tailnet.Machine(dns="alpha.test.invalid"),
            suffix="test.invalid",
            peers={"beta": tailnet.Machine(dns="beta.test.invalid")},
        )
        async with httpx.AsyncClient(transport=transport) as client:
            joined = await commands.join(f"beta:{PORT}", space, client, home)
        assert not joined.reachable and wire == ["/api/server"]
        assert table.read(home) == {"beta": PORT}

        sleeping = False
        alpha = board(home, "alpha", ALPHAS)
        cached = registry.Registry(
            home=home, own="alpha", address=address, transport=transport
        )
        alpha.state.peer_registry = cached
        await looked(cached)
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=alpha), base_url="http://alpha.invalid"
        ) as client:
            listed = (await client.get("/api/workspaces")).json()
            assert listed[0]["name"] == "shop"
            stored = cached.known["beta"].seen
            assert stored.reachable and stored.answered is not None
            sleeping = True
            response = await client.get("/beta/shop/")
            assert (
                response.status_code == 502 and "beta is not reachable" in response.text
            )
            gray = cached.known["beta"].shown()[0]
            assert gray.answered == stored.answered and gray.reachable is False
            assert gray.name == "shop" and gray.waits is None
            counts = wire.count("/api/workspaces")
            assert cached.known["beta"].tried > float("-inf")
            assert (await client.get("/api/workspaces")).json()[1]["name"] == "shop"
            assert wire.count("/api/workspaces") == counts
            assert look.WORKSPACES_PATH in wire

    asyncio.run(run())
