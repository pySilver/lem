"""Names used to address a task session in the owner's Plannotator Inbox."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping


def named(agent: str, session: str) -> str:
    """Keep the original Claude Code name readable by the previous release."""
    return session if agent == "claude" else f"{agent}:{session}"


def codex(environ: Mapping[str, str]) -> bool:
    """A managed session names its agent. Other Codex sessions expose their thread id."""
    agent = environ.get("LEM_AGENT")
    if agent:
        return agent == "codex"
    return bool(environ.get("CODEX_THREAD_ID")) and not environ.get(
        "CLAUDE_CODE_SESSION_ID"
    )


def current(environ: Mapping[str, str]) -> str | None:
    """The native thread in which the caller runs, qualified for Inbox delivery."""
    if codex(environ):
        thread = environ.get("CODEX_THREAD_ID")
        return named("codex", thread) if thread else None
    return environ.get("CLAUDE_CODE_SESSION_ID") or None
