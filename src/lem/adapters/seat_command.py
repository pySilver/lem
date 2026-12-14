"""Build the native child command for one seat. The prompt travels through stdin."""

import json
import re
from typing import TYPE_CHECKING
from uuid import UUID

from lem.adapters import seat_profile
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.ports.harness import Seat


class Access(Frozen, frozen=True, kw_only=True):
    """A one-shot read by default, or a worker with its reach, or a persistent pair seat. A
    reader names in `read` the folders outside its working directory that its brief names
    files in (the main checkout, which holds the task's folder, and Lem's root, which holds its
    standing text), which it reads and does not write. A reader that runs read-only commands
    (the merge agent) names its working directory in `shell`, which its shell may read and not
    write, and in `git` the worktree's own git folder and the common git folder, which its shell
    may not write either."""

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
    """A reader runs restricted: its file tools stay inside its working directory and the
    folders of its `read` (`claude_reader`), and it has no tool that writes. A worker
    runs with neither `--restricted` nor `--safe-mode`, which turn off the user's and the
    project's settings, or CLAUDE.md, skills, plugins and hooks, and with no `--tools`, whose
    list would leave out the `Skill` tool and a plugin's agents: it keeps Claude Code's default
    tools, as a builder of the Agent tool does, and the owner's rules. Its shell runs in Claude
    Code's sandbox, which writes its worktree and the shared git folder of a linked worktree, and
    the task's folder that `--add-dir` adds (Claude Code's sandboxing docs, read 2026-12-11)."""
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
    ]


def claude_reader(access: Access) -> list[str]:
    """A reader's tools: the file tools, with an `--add-dir` for each folder of its `read`, and
    for a reader with a shell the shell too, in Claude Code's sandbox, which allows each command
    and writes no file of `shell`, of the worktree's own git folder or of the common git folder
    (`git`), which that sandbox would otherwise write for a linked worktree, so that no `git
    branch -f` of the reader moves a branch, nor of a folder of `read`, which it would otherwise
    write since `--add-dir` adds it; with no `excludedCommands`, its `lem` runs in the sandbox
    too, as a Codex reader's does."""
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
