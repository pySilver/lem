"""Build the native child command for one seat. The prompt travels through stdin."""

import json
import re
from typing import TYPE_CHECKING
from uuid import UUID

from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.ports.harness import Seat


# Worker shells get the worktree and a private TMPDIR from the parent, no other write root.
WORKTREE_SETTINGS = (
    "sandbox_workspace_write.exclude_slash_tmp=true",
    "sandbox_workspace_write.exclude_tmpdir_env_var=false",
    "sandbox_workspace_write.network_access=false",
    "sandbox_workspace_write.writable_roots=[]",
)


class Access(Frozen, frozen=True, kw_only=True):
    """A one-shot read by default, or a worktree writer or a persistent pair seat."""

    write: bool = False
    keep: bool = False
    resume: str | None = None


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
    mode = "workspace-write" if access.write else "read-only"
    words = [*codex_cli(), "-a", "never"]
    if access.write:
        words.extend(word for setting in WORKTREE_SETTINGS for word in ("-c", setting))
    for server in servers:
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", server):
            raise Refusal(
                "seat-tools",
                "the external tool name cannot be isolated",
                "check the owner's MCP configuration",
            )
        words.extend(("-c", f"mcp_servers.{server}.enabled=false"))
    words.extend(("exec", "--sandbox", mode, "--ignore-rules", "--json"))
    if seat.model:
        words.extend(("--model", seat.model))
    if seat.effort:
        words.extend(("-c", f"model_reasoning_effort={json.dumps(seat.effort)}"))
    if access.resume:
        words.extend(("resume", session_id(access)))
    elif not access.keep:
        words.append("--ephemeral")
    return [*words, "-"]


def claude(seat: Seat, access: Access) -> list[str]:
    """File tools of a restricted Claude session stay inside its working directory. No
    `--safe-mode`: it turns off CLAUDE.md, skills, plugins and hooks, and a builder that runs
    without them loses the owner's rules."""
    words = [
        "claude",
        "--print",
        "--output-format",
        "json",
        "--restricted",
        "--strict-mcp-config",
        "--permission-prompts",
        "none",
    ]
    if access.write:
        words.extend(
            (
                "--tools",
                "Read,Glob,Grep,Edit,Write,Bash",
                "--permission-mode",
                "acceptEdits",
                "--settings",
                CLAUDE_SANDBOX,
            )
        )
    else:
        words.extend(("--tools", "Read,Glob,Grep"))
    if seat.model:
        words.extend(("--model", seat.model))
    if seat.effort:
        words.extend(("--effort", seat.effort))
    if access.resume:
        words.extend(("--resume", session_id(access)))
    elif not access.keep:
        words.append("--no-session-persistence")
    return words


CLAUDE_SANDBOX = json.dumps(
    {
        "sandbox": {
            "enabled": True,
            "failIfUnavailable": True,
            "allowUnsandboxedCommands": False,
            "autoAllowBashIfSandboxed": True,
        }
    }
)
