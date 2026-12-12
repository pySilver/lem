"""Find an Inbox the owner already started, through its status command."""

import os
import shutil
import subprocess

import httpx
import msgspec

from lem.addons.inbox.messages import Door
from lem.hooks import spawn

# The time limit of one call to the Inbox (its status command, or one HTTP call), and the time
# one workspace's look may take before it leaves its other calls to the next look: one look of
# the Inbox (10 s), an unmeasured estimate; the status command took 0.19 s on 2026-12-01
# (`/usr/bin/time`, three runs).
SECONDS = 10
LOOPBACK = frozenset(("127.0.0.1", "::1"))


def status() -> Door:
    """Check the local status, with no command that can start the Inbox, started by
    `posix_spawn` (`hooks/spawn.py`)."""
    program = shutil.which("plannotator")
    if not program:
        return Door(why="not installed")
    try:
        ran = spawn.run(
            (program, "inbox", "status", "--json"),
            environ=os.environ,
            given=None,
            text=False,
            timeout=SECONDS,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return Door(why="failed", said=str(error))
    if ran.returncode:
        return stopped(ran.returncode, ran.stderr.decode(errors="replace").strip())
    return read(ran.stdout)


def stopped(code: int, said: str) -> Door:
    """Report the CLI's absent and unresponsive outcomes."""
    reasons = {1: "not running", 2: "not answering"}
    return Door(why=reasons.get(code, "failed"), said=said)


def read(raw: bytes) -> Door:
    """Only loopback HTTP can receive the local protocol's calls."""
    try:
        found = msgspec.json.decode(raw, type=Door)
    except msgspec.DecodeError:
        return Door(why="failed", said="the Inbox status gave no JSON")
    if not found.running or not local(found.url):
        return Door(why="not answering", said="the Inbox named no loopback address")
    return msgspec.structs.replace(
        found, why=None if found.tailnet_url else "no tailnet address"
    )


def local(given: str | None) -> bool:
    """Reject redirects and any status address off this machine: a loopback address, or a
    name under `localhost`, which names this machine alone (Plannotator 0.29.8 gives
    `http://plannotator.localhost:PORT/`, read 2026-12-01)."""
    try:
        url = httpx.URL(given or "")
    except httpx.InvalidURL:
        return False
    host = url.host
    return (
        url.scheme == "http"
        and (host in LOOPBACK or host == "localhost" or host.endswith(".localhost"))
        and not url.userinfo
        and url.port not in {None, 4536, 4537}
    )


def endpoint(given: str | None) -> str:
    """The Inbox's local MCP address: the port of `given` on 127.0.0.1, the host its `/mcp`
    answers (a call to `plannotator.localhost` is refused as `forbidden_host`, read
    2026-12-01)."""
    port = httpx.URL(given or "").port
    return f"http://127.0.0.1:{port}/mcp"
