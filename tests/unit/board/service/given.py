"""The board's app over one workspace, through Starlette's test client or one ASGI call of the
app (`asked`): the main listener, and the door on a port of its own when a case opens it. No
server, no socket, no network."""

import os
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import anyio
from starlette.testclient import TestClient

from fakes.records import MOMENT
from fakes.repo import run_git
from lem.board import app, install, workspaces
from lem.board.facts import Facts
from lem.board.serving import Serving
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from starlette.applications import Starlette
    from starlette.types import Message, Scope

    from lem.board.door import Door

MAIN = 4999
DOOR = 4998
MAC = "studio.example.ts.net"
OWNER = "owner@example.com"
HOST = "studio"


@dataclass
class Board:
    """A board over one workspace: Lem's home folder, the workspace, the app, and each stop."""

    home: Path
    checkout: Path
    state: Path
    app: Starlette
    stops: list[str] = field(default_factory=list)

    def main(self, client: tuple[str, int] = ("127.0.0.1", 50000)) -> TestClient:
        """A client of the main listener, from `client`."""
        return TestClient(self.app, base_url=f"http://127.0.0.1:{MAIN}", client=client)

    def door(self) -> TestClient:
        """A client of the door's listener, as `tailscale serve` passes a request on."""
        return TestClient(
            self.app, base_url=f"http://127.0.0.1:{DOOR}", client=("127.0.0.1", 50001)
        )


@dataclass
class Answer:
    """What the app answered one ASGI call: its status and its body."""

    status: int
    body: bytes = b""

    @property
    def text(self) -> str:
        """The body as text."""
        return self.body.decode()


def asked(served: Starlette, path: str, headers: list[tuple[bytes, bytes]]) -> Answer:
    """One GET of `path` from 127.0.0.1 to the main listener, with the headers as the case
    writes them: none, one or two `Host` lines, which the test client cannot send, and a
    path that the client would make plain (`..`, `//`)."""
    answer = Answer(0)
    scope: Scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": headers,
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", MAIN),
    }

    async def receive() -> Message:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: Message) -> None:
        if message["type"] == "http.response.start":
            answer.status = message["status"]
        elif message["type"] == "http.response.body":
            answer.body += message.get("body", b"")

    anyio.run(served, scope, receive, send)
    return answer


def workspace_at(folder: Path) -> Path:
    """A main checkout where Lem is set up: an empty repository on `main`, which git opens
    when the reader of the team's file asks it."""
    folder.mkdir(parents=True)
    run_git(folder, "init", "--quiet", "--initial-branch=main")
    (folder / ".lem").mkdir()
    return folder


def made(tmp_path: Path, door: Door | None) -> Board:
    """The board of a workspace `shop`, with the door open when `door` is given."""
    home = tmp_path / "lem-home"
    checkout = workspace_at(tmp_path / "shop")
    workspaces.noted(home, checkout)
    facts = Facts(
        pid=os.getpid(),
        port=MAIN,
        url=f"http://127.0.0.1:{MAIN}/",
        host=HOST,
        aliases=("old-name",),
        install=install.install_of(),
        home=str(home),
        door=None if door is None else door.port,
        tailnet=None if door is None else door.url(),
        started=MOMENT,
    )
    stops: list[str] = []
    serving = Serving(
        home=home,
        environ=os.environ,
        listen="127.0.0.1",
        stop=lambda: stops.append("stop"),
        door=door,
    )
    made_app = app.made(facts, serving)
    return Board(home, checkout, places.state_of(checkout), made_app, stops)
