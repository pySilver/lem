"""Run a bounded child of the task lead in the task's worktree."""

import os
import subprocess
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import seat_profile, seat_reply
from lem.adapters.seat_command import Access, claude, codex, codex_cli, session_id
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.ports.harness import Seat


type Environment = dict[str, str]
# The reader of one agent's standard output (`seat_reply.claude`, `seat_reply.codex`).
type Reader = Callable[[bytes], seat_reply.Reply]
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


class Exited(Refusal):
    """A child that exited non-zero, with what it wrote on standard output: Claude Code and
    Codex each write their own error there, its result or its failed turn, and exit 1 (`claude
    --print --output-format json` 2.1.346 and `codex exec --json` 0.177.3 on an unknown model,
    2026-12-12), with nothing of it on standard error."""

    def __init__(self, refusal: Refusal, said: bytes) -> None:
        """Keep the exit's refusal and the child's standard output."""
        super().__init__(refusal.code, refusal.why, refusal.fix)
        self.said = said


def call(words: list[str], cwd: Path, environ: Environment, prompt: str) -> bytes:
    """Run without a shell. A non-zero exit is refused with standard error, and keeps standard
    output for the agent's own words (`Exited`)."""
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
        why = f"{words[0]} exited {ran.returncode}: {reason}"
        raise Exited(seat_reply.refused(why), ran.stdout)
    return ran.stdout


def answered(
    read: Reader, words: list[str], cwd: Path, environ: Environment, prompt: str
) -> seat_reply.Reply:
    """The child's reply, read by `read`; on a non-zero exit, the refusal with the agent's own
    error words that `read` finds in its standard output, so that `lem seat failed` can read a
    usage limit, or the exit's refusal when its output holds none."""
    try:
        body = call(words, cwd, environ, prompt)
    except Exited as exited:
        raise own_words(read, exited) from exited
    return read(body)


def own_words(read: Reader, exited: Exited) -> Refusal:
    """The exit's refusal with the words of the agent's own refusal of its output beside it."""
    if not exited.said.strip():
        return exited
    try:
        read(exited.said)
    except Refusal as refusal:
        return seat_reply.refused(f"{exited.why}; {refusal.why}")
    except msgspec.DecodeError:
        return exited
    return exited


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
            reply = answered(seat_reply.codex, words, cwd, environ, prompt)
        elif seat.agent == "claude":
            words = claude(seat, access)
            reply = answered(seat_reply.claude, words, cwd, environ, lems(prompt))
        else:
            raise seat_reply.refused(f"there is no harness for {seat.agent!r}")
    except msgspec.DecodeError as error:
        raise seat_reply.refused(
            f"{seat.agent} returned an unreadable result"
        ) from error
    if access.resume and reply.session_id != session_id(access):
        raise seat_reply.refused("the reply came from another conversation")
    return reply
