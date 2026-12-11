"""Serve the afternoon through Lem's own Starlette routes on a test-owned loopback socket."""

import os
import time
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from socket import AF_INET, SOCK_STREAM, socket
from threading import Event, Thread
from typing import TYPE_CHECKING

import uvicorn

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.repo import git_env, run_git
from fakes.terminal import FakeTerminal
from fixtures.board import beside
from fixtures.board.moments import HOST, NOW
from fixtures.board.receipt import RECEIPT, TIP
from lem.adapters import git_cli
from lem.app import wiring
from lem.board import app, install, workspaces
from lem.board.duties.memory import MEMORY
from lem.board.facts import Facts
from lem.board.serving import Serving
from lem.kernel import clock
from lem.ports.terminal import Pane
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from pathlib import Path

    import pytest
    from starlette.applications import Starlette
    from starlette.types import ASGIApp, Message, Receive, Scope, Send

    from lem.records.record import Record

LOCAL = "127.0.0.1"
OWNER_PORTS = frozenset({4536, 4537})


@dataclass
class Terminal(FakeTerminal):
    """The test reads each session the board selected in agterm, in order."""

    selections: list[str] = field(default_factory=list)

    def select(self, session: str) -> None:
        super().select(session)
        self.selections.append(session)


@dataclass(frozen=True)
class Board:
    """The workspace and the real address of its running board."""

    checkout: Path
    terminal: Terminal
    url: str
    forge: LocalForge
    stream_silent: Event

    @property
    def state(self) -> Path:
        return places.state_of(self.checkout)

    def task(self, slug: str, tail: str = "") -> str:
        return f"{self.url}/tasks/{slug}{tail}"

    def record(self, slug: str) -> Record:
        return tasks.read(self.state, slug)


def afternoon(folder: Path, lay: Callable[[Path], Path] = beside.lay) -> Path:
    """Put the demo's files, or those `lay` writes, in a real repository for the acts that need
    Git, with `main` pushed to an origin beside it whose default branch the checkout records:
    the reader of the team's file refuses a repository with no such record where another
    branch (the refund line's) holds the file."""
    checkout = lay(folder)
    beside.write(checkout / ".gitignore", ".lem/state/\n.lem/worktrees/\n")
    beside.write(
        checkout / "invoice/footer.py", "def footer(order):\n    return order.address\n"
    )
    beside.write(checkout / "AGENTS.md", "# The shop\n")
    beside.write(
        checkout / "tests/test_export.py", "def test_monthly():\n    assert True\n"
    )
    run_git(checkout, "init", "--quiet", "--initial-branch=main")
    run_git(checkout, "add", "--all")
    run_git(checkout, "commit", "--quiet", "--message", "the demo afternoon")
    origin = folder / "origin.git"
    run_git(folder, "init", "--quiet", "--bare", "--initial-branch=main", str(origin))
    run_git(checkout, "remote", "add", "origin", str(origin))
    run_git(checkout, "push", "--quiet", "origin", "main")
    run_git(checkout, "remote", "set-head", "origin", "--auto")
    proposed_on_a_real_branch(checkout)
    return checkout


def proposed_on_a_real_branch(checkout: Path) -> None:
    """Give the refund line's open proposal a branch git reads, at a commit of its own, and put
    that commit where the demo's files name a made-up tip, so that what git says of the branch
    (`board/views/branch.py`) and the task's files name one commit."""
    folder = places.state_of(checkout) / "tasks" / RECEIPT.task.slug
    branch = RECEIPT.task.branch
    if not folder.is_dir() or branch is None:
        return
    tree = run_git(checkout, "rev-parse", "main^{tree}")
    tip = run_git(checkout, "commit-tree", tree, "-p", "main", "-m", "Show the refund")
    run_git(checkout, "branch", branch, tip)
    for path in folder.rglob("*"):
        if path.is_file():
            path.write_bytes(path.read_bytes().replace(TIP.encode(), tip.encode()))


def terminal_for(checkout: Path) -> Terminal:
    terminal = Terminal()
    for slug, acts in beside.ACTS:
        for act in acts:
            if isinstance(act, beside.Open):
                terminal.panes[act.session] = Pane(
                    id=act.session,
                    name=slug,
                    cwd=str(checkout),
                    workspace=act.workspace,
                )
    return terminal


def application(
    checkout: Path,
    home: Path,
    port: int,
    terminal: Terminal,
    patch: pytest.MonkeyPatch,
    forge: LocalForge,
) -> Starlette:
    workspaces.changed(home, str(checkout), add=True)
    env = git_env()
    fake = ModelGit(checkout)
    ports = fake_ports(fake, forge, terminal)
    patch.setattr(
        wiring, "bound", lambda place: replace(ports, git=git_cli.bind(place))
    )
    patch.setattr(clock, "now", lambda: NOW)
    facts = Facts(
        pid=os.getpid(),
        port=port,
        url=f"http://{LOCAL}:{port}/",
        host=HOST,
        home=str(home),
        install=install.install_of(),
        started=NOW,
    )
    serving = Serving(home=home, environ=env, listen=LOCAL, stop=lambda: None)
    return app.made(facts, serving)


def stream_link(served: ASGIApp, silent: Event) -> ASGIApp:
    """Let a case stop the stream's bytes while its HTTP connection stays open."""

    async def forward(scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not scope["path"].endswith("/stream"):
            await served(scope, receive, send)
            return

        async def stream(message: Message) -> None:
            if (
                silent.is_set()
                and message["type"] == "http.response.body"
                and message.get("body")
                and message.get("more_body")
            ):
                return
            await send(message)

        await served(scope, receive, stream)

    return forward


@contextmanager
def serve(
    folder: Path, patch: pytest.MonkeyPatch, lay: Callable[[Path], Path] = beside.lay
) -> Generator[Board]:
    """Hold a kernel-assigned port from bind through shutdown, over the afternoon or the
    workspace that `lay` writes."""
    assert os.environ["LEM_SERVE"] == "off"
    home = folder / "lem-home"
    checkout = afternoon(folder, lay)
    terminal = terminal_for(checkout)
    forge = LocalForge(ModelGit(checkout), name="acme/shop")
    with socket(AF_INET, SOCK_STREAM) as listener:
        listener.bind((LOCAL, 0))
        port = listener.getsockname()[1]
        assert port not in OWNER_PORTS
        listener.listen()
        served = application(checkout, home, port, terminal, patch, forge)
        silent = Event()
        server = uvicorn.Server(
            uvicorn.Config(
                stream_link(served, silent),
                log_config=None,
                access_log=False,
                timeout_graceful_shutdown=5,
            ),
        )
        thread = Thread(target=server.run, kwargs={"sockets": [listener]})
        thread.start()
        try:
            deadline = time.monotonic() + 10
            while (
                not server.started and thread.is_alive() and time.monotonic() < deadline
            ):
                time.sleep(0.02)
            assert server.started, "the scratch board did not start"
            yield Board(
                checkout,
                terminal,
                f"http://{LOCAL}:{port}/{HOST}/{checkout.name}",
                forge,
                silent,
            )
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            assert not thread.is_alive(), "the scratch board did not stop"
            for worker in MEMORY.of(checkout).merging.values():
                worker.join(timeout=10)
                assert not worker.is_alive(), "the scratch merge worker did not stop"
