"""Read the effective capabilities reported by a private Codex app-server over stdio."""

import subprocess
from contextlib import ExitStack
from threading import Timer
from typing import TYPE_CHECKING

import msgspec

from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


class Reply(Frozen, frozen=True, kw_only=True):
    """One response or notification from the app-server."""

    id: int | None = None
    answer: msgspec.Raw = msgspec.field(default=msgspec.Raw(b"null"), name="result")


def call(
    server: subprocess.Popen[bytes],
    number: int,
    method: str,
    arguments: dict[str, object],
) -> bytes:
    """One request on the private stdio connection. Pass notifications on the way."""
    if server.stdin is None or server.stdout is None:
        raise OSError("the Codex app-server has no pipes")
    request = {"id": number, "method": method, "params": arguments}
    encoded = msgspec.json.encode(request)
    server.stdin.writelines((encoded, b"\n"))
    server.stdin.flush()
    replies = (msgspec.json.decode(line, type=Reply) for line in server.stdout)
    reply = next((response for response in replies if response.id == number), None)
    if reply is None or bytes(reply.answer) == b"null":
        raise OSError(f"the Codex app-server did not answer {method}")
    return bytes(reply.answer)


type Arguments = dict[str, object]


def query(
    cwd: Path, environ: Mapping[str, str], method: str, arguments: Arguments
) -> bytes:
    """The answer to one request `method` of a private app-server in `cwd`, after its
    `initialize`. A stuck app-server must not hold the task lock."""
    with (
        subprocess.Popen(
            ("codex", "app-server", "--stdio"),
            cwd=cwd,
            env=environ,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        ) as server,
        ExitStack() as cleanup,
    ):
        cleanup.callback(server.terminate)
        timeout = Timer(10, server.kill)
        timeout.start()
        cleanup.callback(timeout.cancel)
        call(
            server,
            1,
            "initialize",
            {
                "clientInfo": {"name": "lem", "version": "1"},
                "capabilities": {"experimentalApi": True},
            },
        )
        return call(server, 2, method, arguments)
