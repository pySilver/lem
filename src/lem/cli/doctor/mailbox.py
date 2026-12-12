"""The mailbox waiter that brings a wake into an idle Claude Code session.

A turn that ended on an API error, such as the 429 of the plan limit, runs Claude Code's
`StopFailure` hooks instead of its `Stop` hooks, so the waiter wakes a pane that waited for the
plan limit only with a `StopFailure` entry (the probe of 2026-12-11 on Claude Code 2.1.345, task
plan-limit-waits-and-wakes-in-place). The row names each missing event with the block to add, in
the form of the recipe's `Stop` entry, and writes nothing: the settings file is the owner's.
"""

import shlex
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters.claude_plugin import claude_home, decoded
from lem.cli.doctor import tool_words
from lem.cli.doctor.tools import tool_row

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look
    from lem.cli.doctor.row import Row

EVENTS = ("SessionStart", "Stop", "StopFailure", "UserPromptSubmit")
# The waiter's own fields of the block to add, as the recipe's `Stop` entry and the probe's
# `settings.json` give them (2026-12-11).
WAIT_MS = 2_000_000
REWAKE_SUMMARY = "chat received"
PROGRAM = tool_words.MAILBOX.program
WAITER = f"{PROGRAM} claude-hook"


class Hook(msgspec.Struct, frozen=True):
    """The fields that make a command hook a mailbox waiter."""

    kind: str = msgspec.field(name="type")
    command: str = ""
    rewakes: bool = msgspec.field(default=False, name="asyncRewake")

    def waits(self) -> bool:
        """Whether this hook runs the waiter with Claude Code's wake enabled."""
        if self.kind != "command" or not self.rewakes:
            return False
        try:
            program, selector = shlex.split(self.command)
        except ValueError:
            return False
        return (
            Path(program).name == tool_words.MAILBOX.program
            and selector == "claude-hook"
        )


class HookGroup(msgspec.Struct, frozen=True):
    """The hooks under one matcher of a Claude Code event."""

    hooks: tuple[Hook, ...]


class Settings(msgspec.Struct, frozen=True):
    """The user settings of Claude Code, by the keys that control its hooks."""

    disabled: bool = msgspec.field(default=False, name="disableAllHooks")
    hooks: dict[str, tuple[HookGroup, ...]] = msgspec.field(default_factory=dict)

    def has_waiter(self, event: str) -> bool:
        """Whether the event has a mailbox waiter."""
        return any(
            hook.waits() for group in self.hooks.get(event, ()) for hook in group.hooks
        )


def block(events: list[str]) -> str:
    """The entries to add under `hooks` for each of `events`, as JSON."""
    waiter = {
        "type": "command",
        "command": WAITER,
        "timeout": WAIT_MS,
        "asyncRewake": True,
        "rewakeSummary": REWAKE_SUMMARY,
    }
    groups = {event: [{"hooks": [waiter]}] for event in events}
    return msgspec.json.encode(groups).decode()


def absent(events: list[str], path: Path) -> str:
    """The detail of a row whose waiter lacks `events`: each named, and the block to add."""
    named = ", ".join(events)
    return f"mailbox hook is missing for {named} in {path}; add under hooks: {block(events)}"


def mailbox_row(look: Look) -> Row:
    """Find the mailbox program and its waiter in the active user settings."""
    row = tool_row(look, tool_words.MAILBOX)
    if not row.found:
        return row
    path = claude_home({**look.environ, "HOME": str(look.home)}) / "settings.json"
    settings = decoded(path, Settings)
    if settings is None:
        return msgspec.structs.replace(row, found=False, detail=f"cannot read {path}")
    if settings.disabled:
        return msgspec.structs.replace(
            row, found=False, detail=f"disableAllHooks is true in {path}"
        )
    missing = [event for event in EVENTS if not settings.has_waiter(event)]
    if missing:
        return msgspec.structs.replace(row, found=False, detail=absent(missing, path))
    return row
