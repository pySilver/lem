"""Build the native child command for one seat. The prompt travels through stdin."""

import json
import re
from typing import TYPE_CHECKING
from uuid import UUID

from lem.adapters import claude_checkouts, seat_profile
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.ports.harness import Seat


class Access(Frozen, frozen=True, kw_only=True):
    """A one-shot read by default, a worker or a persistent pair seat. `read` adds folders outside
    the reader's working directory. For read-only commands name that directory in `shell` and
    both git folders in `git` so the sandbox bars writes there too.
    """

    reach: seat_profile.Reach | None = None
    read: tuple[str, ...] = ()
    shell: str | None = None
    git: tuple[str, ...] = ()
    keep: bool = False
    resume: str | None = None

    @property
    def write(self) -> bool:
        """Whether the seat is a worker, which writes within its reach."""
        return self.reach is not None


def session_id(access: Access) -> str:
    """Resume only an exact native conversation."""
    try:
        return str(UUID(access.resume or ""))
    except ValueError as error:
        raise Refusal(
            "seat-thread",
            "the native conversation id is invalid",
            "use the session id from the owner's pair record",
        ) from error


def codex_cli() -> list[str]:
    """The same enabled capabilities for server discovery and the native child."""
    return [
        "codex",
        "--no-daemon",
        "--disable",
        "apps",
        "--disable",
        "plugins",
        "--disable",
        "hooks",
    ]


def codex(seat: Seat, access: Access, servers: tuple[str, ...]) -> list[str]:
    """The native sandbox holds the child to its role. External tools cannot act for it."""
    words = [*codex_cli(), "-a", "never", *codex_reach(access)]
    words.extend(word for server in servers for word in server_off(server))
    words.extend(("exec", *codex_mode(access), "--json"))
    if seat.model:
        words.extend(("--model", seat.model))
    if seat.effort:
        words.extend(("-c", f"model_reasoning_effort={json.dumps(seat.effort)}"))
    if access.resume:
        words.extend(("resume", session_id(access)))
    elif not access.keep:
        words.append("--ephemeral")
    return [*words, "-"]


def codex_reach(access: Access) -> list[str]:
    """A worker's write profile (`seat_profile`), with no network; none for a reader, whose
    read-only sandbox reads the whole machine, the folders of its `read` too."""
    if access.reach is None:
        return []
    table = seat_profile.filesystem(access.reach)
    return seat_profile.config(table, network=False)


def codex_mode(access: Access) -> tuple[str, ...]:
    """A reader reads, and no rule of the developer's runs a command of it outside the sandbox.
    A worker keeps the developer's Codex rules, so that the rule that lets Codex run `lem` runs
    its `lem` commands outside the sandbox."""
    if access.reach is None:
        return ("--sandbox", "read-only", "--ignore-rules")
    return ()


def server_off(server: str) -> tuple[str, str]:
    """The words that turn one external tool off; refused for a name that cannot be one."""
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", server):
        raise Refusal(
            "seat-tools",
            "the external tool name cannot be isolated",
            "check the owner's MCP configuration",
        )
    return ("-c", f"mcp_servers.{server}.enabled=false")


def claude(seat: Seat, access: Access) -> list[str]:
    """A Claude seat's line; its reach decides the tools (`claude_reach`)."""
    words = ["claude", "--print", "--output-format", "json", *claude_reach(access)]
    if seat.model:
        words.extend(("--model", seat.model))
    if seat.effort:
        words.extend(("--effort", seat.effort))
    if access.resume:
        words.extend(("--resume", session_id(access)))
    elif not access.keep:
        words.append("--no-session-persistence")
    return words


def claude_reach(access: Access) -> list[str]:
    """Give a reader no tool that writes (`claude_reader`). Keep a worker's default tools and
    settings so its skills, hooks and the owner's rules apply. Its sandbox writes the worktree,
    shared git folder and task folder from `--add-dir` (Claude Code sandboxing docs, read
    2026-12-11).
    """
    if access.reach is None:
        return ["--restricted", *CLAUDE_COMMON, *claude_reader(access)]
    return [
        *CLAUDE_COMMON,
        "--permission-mode",
        "acceptEdits",
        "--settings",
        CLAUDE_SANDBOX,
        "--add-dir",
        access.reach.task,
        *claude_checkouts.brief_reads(access.reach.common),
    ]


def claude_settings(access: Access) -> tuple[str, ...]:
    """The words of `claude_reach(access)` that choose the settings, and so the login, a Claude
    seat loads: `--restricted` leaves out the user's settings, and a `--settings` with its value
    takes the place of the one a wrapper of `claude` passes."""
    words = claude_reach(access)
    kept: list[str] = []
    for at, word in enumerate(words):
        if word == "--restricted":
            kept.append(word)
        elif word == "--settings":
            kept.extend(words[at : at + 2])
    return tuple(kept)


def claude_reader(access: Access) -> list[str]:
    """Give a reader file tools and `--add-dir` for each extra folder. For a shell, bar writes
    there, in `shell` and in both git folders. The sandbox would otherwise let a reader move a
    branch. Keep `excludedCommands` empty so `lem` stays inside too.
    """
    added = [word for folder in access.read for word in ("--add-dir", folder)]
    if access.shell is None:
        return ["--tools", "Read,Glob,Grep", *added]
    sandbox = {
        "enabled": True,
        "failIfUnavailable": True,
        "allowUnsandboxedCommands": False,
        "autoAllowBashIfSandboxed": True,
        "filesystem": {"denyWrite": [access.shell, *access.git, *access.read]},
    }
    return [
        "--tools",
        "Read,Glob,Grep,Bash",
        "--settings",
        json.dumps({"sandbox": sandbox}),
        *added,
    ]


CLAUDE_COMMON = ("--strict-mcp-config", "--permission-prompts", "none")
CLAUDE_SANDBOX = json.dumps(
    {
        "sandbox": {
            "enabled": True,
            "failIfUnavailable": True,
            "allowUnsandboxedCommands": False,
            "autoAllowBashIfSandboxed": True,
            # Lem's own commands write Lem's state and its home, outside the worktree; the
            # owner's permission rule for `lem` decides them, as for a builder of Claude Code's
            # Agent tool.
            "excludedCommands": ["lem *"],
        }
    }
)
