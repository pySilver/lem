"""Run a bounded child of the task lead in the task's worktree."""

import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import seat_profile, seat_reply
from lem.adapters.seat_command import Access, claude, codex, codex_cli, session_id
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.ports.harness import Seat


type Environment = dict[str, str]
# The reader of one agent's standard output (`seat_reply.claude`, `seat_reply.codex`).
type Reader = Callable[[bytes], seat_reply.Reply]
# The tag around the prompt of a Claude child (`lems`).
TAG = "lem-brief"
# Claude Code gives sandboxed Bash a shared folder again for a long CLAUDE_CODE_TMPDIR
# (code.claude.com/docs/en/env-vars). On 2.1.353, 2026-12-21, a path of 33 bytes worked;
# 41 and 74 did not. Count the path as passed, before a link such as /tmp is resolved.
SHORT = 33
# The slash, lem- and the eight characters TemporaryDirectory adds on Python 3.14.
SUFFIX = 13


class Server(Frozen, frozen=True, kw_only=True):
    """The configured MCP server name, without any account settings."""

    name: str
    enabled: bool


def environment(agent: str, slug: str, access: Access) -> dict[str, str]:
    """A child cannot register as the lead or inherit the lead's Inbox identity. Only Codex keeps
    `LEM_TASK` for the fence and its worker profile (`seat_profile.ENV`). Claude hooks would
    register the child as lead. Clear the parent sandbox mark so Codex marks its own commands.
    `LEM_SEAT_WORKER` marks the child's line of the task's sessions as a child's, which only the
    reply's rule of an open of the release before reads (`hooks/session.py:child_of`)."""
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
        "LEM_SEAT_WORKER": "1",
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


def short_parent() -> Path:
    """A Claude lead's sandbox can write its short temporary folder, but not /tmp itself.
    A terminal on a Mac usually gives a long folder, and can write /tmp."""
    parent = Path(gettempdir())
    if len(os.fsencode(parent)) + SUFFIX > SHORT:
        return Path(os.sep, "tmp")
    return parent


def scratch_of(*, claude_worker: bool) -> TemporaryDirectory[str]:
    """Keep the worker out of Claude Code's shared folder even on a long system path."""
    if not claude_worker:
        return TemporaryDirectory(prefix="lem-seat-")
    try:
        return TemporaryDirectory(prefix="lem-", dir=short_parent())
    except OSError as error:
        raise Refusal(
            "seat-scratch",
            f"cannot make a private folder for the Claude Code worker: {error}",
            "set TMPDIR to a short writable folder before the owner repeats the step",
        ) from error


def run(
    seat: Seat, cwd: Path, prompt: str, *, access: Access, slug: str = ""
) -> seat_reply.Reply:
    """Run the requested harness and return its own conversation id and final answer."""
    claude_worker = seat.agent == "claude" and access.write
    with scratch_of(claude_worker=claude_worker) as scratch:
        environ = {**environment(seat.agent, slug, access), "TMPDIR": scratch}
        if claude_worker:
            environ["CLAUDE_CODE_TMPDIR"] = scratch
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
