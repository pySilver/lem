"""The board server's start (row X094 of area 12 of the merged list of 2026-12-08), which drops
the variables of the session that started it.

No case starts a process or listens on a port. The start's socket is bound to port 0 with no
listen, and its serve is a stand-in that returns at once."""

import os
import socket
from typing import TYPE_CHECKING

from lem.board import listening, opening, server

if TYPE_CHECKING:
    from pathlib import Path

    import pytest
    from starlette.applications import Starlette

# The variables of the session that started the server (`opening.SESSION`), each with a value.
SESSION = {
    "AGTERM_SESSION_ID": "a7f3",
    "AGT_SESSION_ID": "a7f3",
    "AGT_SOCKET": "/tmp/agterm.sock",
    "LEM_TASK": "export-notes",
    "LEM_PLUGIN_ROOT": "/lem/plugin",
    "CLAUDE_PLUGIN_ROOT": "/lem/plugin",
}


def test_the_start_drops_the_variables_of_the_session_that_started_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """X094: the server's start, on an environment with the six variables of a session and
    `PATH`, serves with an environment that lost each of the six and kept every other name with
    its value. A name of the pattern that the shell of the run holds (agterm's `AGT_WINDOW_ID`,
    which `tests/conftest.py` does not clear) goes first, by the monkeypatch, which puts it back
    after the case: the start drops it from `os.environ` itself."""
    for name in tuple(filter(opening.SESSION.fullmatch, os.environ)):
        monkeypatch.delenv(name)
    for name, word in SESSION.items():
        monkeypatch.setenv(name, word)
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    kept = {name: word for name, word in os.environ.items() if name not in SESSION}
    apps: list[Starlette] = []
    with socket.socket() as sock:
        sock.bind((listening.HOST, 0))
        monkeypatch.setattr(listening, "sockets", lambda host, port, door: [sock])
        monkeypatch.setattr(server, "served", lambda board, held: None)
        server.run(0, verbose=False, home=tmp_path, bind=apps.append)
    [app] = apps
    assert dict(app.state.environ) == kept
