"""Run a bounded child of the task lead in the task's worktree."""

import os
import subprocess
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import seat_profile, seat_reply
from lem.adapters.seat_command import Access, claude, codex, codex_cli, session_id
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.harness import Seat


type Environment = dict[str, str]
# The tag around the prompt of a Claude child (`lems`).
TAG = "lem-brief"


class Server(Frozen, frozen=True, kw_only=True):
    """The configured MCP server name, without any account settings."""

    name: str
    enabled: bool


def environment(agent: str, slug: str, access: Access) -> dict[str, str]:
    """A child cannot register as the lead or inherit the lead's Inbox identity. A Codex child,
    whose hooks are off, keeps its task in `LEM_TASK`, so that `lem fence` counts its test runs
    for the task, and a Codex worker carries its profile, which `lem fence` and `lem serial` run
    its command in (`seat_profile.ENV`). A Claude child runs its hooks, and with `LEM_TASK` it
    would write a session line of the task, as its lead. Codex marks a command of its own sandbox
    itself, so the child starts with no such mark of the process that started it."""
    excluded = {
        "LEM_TASK",
        "LEM_PLUGIN_ROOT",
        "CLAUDE_PLUGIN_ROOT",
        "PLANNOTATOR_SESSION_TAG",
        "CLAUDE_CODE_SESSION_ID",
        "CODEX_THREAD_ID",
        "CLAUDECODE",
        seat_profile.ENV,
        seat_profile.HELD,
        seat_profile.SANDBOX,
    }
    kept = dict(os.environ)
    for key in excluded:
        kept.pop(key, None)
    own: dict[str, str] = {}
    if agent == "codex":
        own = {"LEM_TASK": slug} if slug else {}
        if access.reach is not None:
            own[seat_profile.ENV] = seat_profile.filesystem(access.reach)
    return {
        **kept,
        **own,
        "LEM_AGENT": agent,
        # A child commits locally. Only the landing exchanges refs with a remote.
        "GIT_ALLOW_PROTOCOL": "",
    }


def servers(cwd: Path, environ: Environment) -> tuple[str, ...]:
    """Disable every enabled external tool in the child's effective configuration."""
    rows = call([*codex_cli(), "mcp", "list", "--json"], cwd, environ, "")
    return tuple(
        one.name
        for one in msgspec.json.decode(rows, type=tuple[Server, ...])
        if one.enabled
    )


def call(words: list[str], cwd: Path, environ: Environment, prompt: str) -> bytes:
    """Run without a shell. Only stderr can contain the native failure for the owner."""
    encoded = prompt.encode()
    try:
        ran = subprocess.run(
            words,
            cwd=cwd,
            env=environ,
            input=encoded,
            capture_output=True,
            check=False,
        )
    except OSError as error:
        raise seat_reply.refused(f"could not start {words[0]}: {error}") from error
    if ran.returncode:
        reason = ran.stderr.decode(errors="replace").strip()
        raise seat_reply.refused(f"{words[0]} exited {ran.returncode}: {reason}")
    return ran.stdout


def run(
    seat: Seat, cwd: Path, prompt: str, *, access: Access, slug: str = ""
) -> seat_reply.Reply:
    """Run the requested harness and return its own conversation id and final answer."""
    with TemporaryDirectory(prefix="lem-seat-") as scratch:
        environ = {**environment(seat.agent, slug, access), "TMPDIR": scratch}
        return execute(seat, cwd, prompt, access, environ)


def lems(prompt: str) -> str:
    """A Claude child's prompt, in a tag of Lem's. Its hooks run, Lem's correction hook too,
    and that hook sends no prompt that opens with `<`, the form of a text an agent's machinery
    puts into a user turn (`hooks/corrections.INJECTED`): so a worker's brief is never taken
    for the owner's words. A Codex child runs with its hooks off."""
    return f"<{TAG}>\n{prompt}\n</{TAG}>"


def execute(
    seat: Seat, cwd: Path, prompt: str, access: Access, environ: Environment
) -> seat_reply.Reply:
    """The native process sees only its task and its private temporary directory as writable."""
    try:
        if seat.agent == "codex":
            words = codex(seat, access, servers(cwd, environ))
            reply = seat_reply.codex(call(words, cwd, environ, prompt))
        elif seat.agent == "claude":
            words = claude(seat, access)
            reply = seat_reply.claude(call(words, cwd, environ, lems(prompt)))
        else:
            raise seat_reply.refused(f"there is no harness for {seat.agent!r}")
    except msgspec.DecodeError as error:
        raise seat_reply.refused(
            f"{seat.agent} returned an unreadable result"
        ) from error
    if access.resume and reply.session_id != session_id(access):
        raise seat_reply.refused("the reply came from another conversation")
    return reply
