"""Each journey has a home folder of Lem of its own, with the load gate taken away.

The entry gives each pytest process one home (`tests/conftest.py`). The gate keeps the machine's
line and its places there (`app/landing/checks_gate.py`), so one journey could wait behind
another on the same worker. Each journey starts with a home of its own whose `machine.toml` sets
`[load] start = 0`; its places are its own. A journey that tests the gate sets its own number
there (`tests/journeys/landing/test_checks.py`, `machine`).

The board server's process of a task's fixed landing step (`board/duties/landing.py`) runs in
this process, to its end, so that it reads the journey's ports, as each command of a journey
does; what it prints goes nowhere, as the server's own process prints into nothing.
"""

import contextlib
import io
import os
import socket
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from lem.board import machine
from lem.board.duties import landing
from lem.cli import lazy
from lem.kernel import fence, folders

if TYPE_CHECKING:
    from collections.abc import Callable

NO_GATE = "[load]\nstart = 0\n"


@dataclass(frozen=True)
class Ended:
    """The server's process of a step, which ended with `code`."""

    code: int

    def poll(self) -> int:
        return self.code


@pytest.fixture(autouse=True)
def server_takes(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """`lem serve take SLUG` as the board server starts it, run here to its end: each task it
    ran for, in order."""
    ran: list[str] = []

    def spawned(checkout: Path, slug: str) -> Ended:
        ran.append(slug)
        with contextlib.redirect_stdout(io.StringIO()):
            code = lazy.main(["--repo", str(checkout), "serve", "take", slug])
        return Ended(code)

    monkeypatch.setattr(landing, "spawned", spawned)
    return ran


@pytest.fixture(autouse=True)
def own_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A home folder of Lem for this journey alone, whose machine has no load gate."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "own-config"))
    home = folders.home_for_writing({"XDG_CONFIG_HOME": str(tmp_path / "own-config")})
    (home / "machine.toml").write_text(NO_GATE)
    return home


@pytest.fixture
def free_port() -> Callable[[], int]:
    """Give each server a loopback port the tests keep for it until the run ends."""
    claims = Path(os.environ[fence.TEST_ROOT]) / "journey-ports"
    claims.mkdir(exist_ok=True)

    def claim() -> int:
        # The child takes a port number, so the socket closes before the child binds.
        # Claim the number while the socket is bound so another worker cannot take it.
        while True:
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
                if port in {machine.PORT, machine.DOOR_PORT}:
                    continue
                try:
                    (claims / str(port)).touch(exist_ok=False)
                except FileExistsError:
                    continue
                return port

    return claim
