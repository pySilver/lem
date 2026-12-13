"""The mailbox program, and the waiter that brings a wake into an idle Claude Code pane.

A task's session on Claude Code has one row for both: the program on the PATH and its waiter in
the user settings, each required, since that session has no stand-in. A task's session on Codex
has the program's row alone, required in every project, and a row of the waiter of its own only
while a planner or a reviewer runs on Claude Code (`active.py`): without the waiter, such a pane
does not wake for the plan talk's messages. That row is recommended when a fallback on another
agent, whose program is on this Mac, stands in for each of them, and says which of the two holds.
Both rows share the one read of the waiter, `lacks_waiter`.

A turn that ended on an API error, such as the 429 of the plan limit, runs Claude Code's
`StopFailure` hooks instead of its `Stop` hooks, so the waiter wakes a pane that waited for the
plan limit only with a `StopFailure` entry (the probe of 2026-12-11 on Claude Code 2.1.345, task
plan-limit-waits-and-wakes-in-place). A row names each missing event with the block to add, in
the form of the recipe's `Stop` entry, and writes nothing: the settings file is the owner's. A
missing program's row says in one line what the program is and how to install it.
"""

import shlex
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters.claude_plugin import claude_home, decoded
from lem.app.landing.stand_ins import AGENTS, SEATS
from lem.cli.doctor import tool_words
from lem.cli.doctor.row import RECOMMENDED, Need, Row
from lem.cli.doctor.tools import tool_row

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

EVENTS = ("SessionStart", "Stop", "StopFailure", "UserPromptSubmit")
# The waiter's own fields of the block to add, as the recipe's `Stop` entry and the probe's
# `settings.json` give them (2026-12-11).
WAIT_MS = 2_000_000
REWAKE_SUMMARY = "chat received"
PROGRAM = tool_words.MAILBOX.program
WAITER = f"{PROGRAM} claude-hook"
HOOK_NAME = "Claude Code mailbox hook"
# What a missing program's row says, in a session on Claude Code and on Codex alike.
INSTALL = (
    f"{PROGRAM} is the program of agterm's two-agent mailbox chat recipe, which carries the "
    "messages between the agents' panes: the owner installs it by the recipe's setup, "
    f"{tool_words.MAILBOX_RECIPE}"
)
CODEX_SESSION_USE = (
    "agterm's pane mail of a task: the board's lines to an idle lead (a merge, a conflict, its "
    "turn in the queue, the end of the plan limit it waited for), and the messages between "
    "the defender and the reviewer of a plan talk"
)
ADD_WAITER = (
    f"The owner adds the command hook `{WAITER}` with `asyncRewake: true` to SessionStart, "
    "Stop, StopFailure and UserPromptSubmit in the Claude Code user settings; the row's "
    "detail gives the block of each event that lacks it. Leave hooks enabled."
)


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


def settings_path(look: Look) -> Path:
    """The Claude Code user settings of the call's home."""
    return claude_home({**look.environ, "HOME": str(look.home)}) / "settings.json"


def lacks_waiter(look: Look) -> str | None:
    """Why the user settings wake no idle Claude Code pane: the file does not read, hooks are
    off, or an event lacks the waiter, named with its block; None when each of `EVENTS` has
    it."""
    path = settings_path(look)
    settings = decoded(path, Settings)
    if settings is None:
        return f"cannot read {path}"
    if settings.disabled:
        return f"disableAllHooks is true in {path}"
    missing = [event for event in EVENTS if not settings.has_waiter(event)]
    return absent(missing, path) if missing else None


def mailbox_row(look: Look) -> Row:
    """Find the mailbox program and its waiter in the active user settings, for a task's
    session on Claude Code."""
    row = tool_row(look, tool_words.MAILBOX)
    if not row.found:
        return msgspec.structs.replace(row, without_it=INSTALL)
    lack = lacks_waiter(look)
    if lack is None:
        return row
    return msgspec.structs.replace(row, found=False, detail=lack)


def program_row(look: Look) -> Row:
    """The mailbox program alone, for a task's session on Codex: its words name no Claude Code
    hook, which has a row of its own only where a seat needs it (`hook_row`)."""
    row = tool_row(look, tool_words.MAILBOX)
    return msgspec.structs.replace(row, used_for=CODEX_SESSION_USE, without_it=INSTALL)


def named(jobs: tuple[str, ...]) -> str:
    """The jobs as a person reads them: `the planner and the reviewer`."""
    said = [SEATS.get(job, f"the {job}") for job in jobs]
    *rest, last = said
    if not rest:
        return last
    first = ", ".join(rest)
    return f"{first} and {last}"


def hook_row(
    look: Look, need: Need, jobs: tuple[str, ...], fallback: str | None
) -> Row:
    """The waiter for the jobs on Claude Code that get pane mail beside a task's session on
    Codex; recommended when the fallback on another agent stands in for each on this Mac."""
    roles = named(jobs)
    if need == RECOMMENDED:
        agent = AGENTS.get(fallback or "", "another agent")
        cover = (
            f"The fallback on {agent} covers {roles} on this Mac, so this hook is only "
            "recommended."
        )
    else:
        cover = (
            f"No fallback on another agent whose program is on this Mac covers {roles}, so "
            "this hook is required."
        )
    lack = lacks_waiter(look)
    return Row(
        name=HOOK_NAME,
        need=need,
        found=lack is None,
        detail=lack or str(settings_path(look)),
        used_for=(
            f"{roles} on Claude Code wake for the plan talk's messages through this waiter "
            "in the Claude Code user settings"
        ),
        without_it=(
            f"{roles.capitalize()} on Claude Code do not wake for the plan talk's messages. "
            f"{cover} {ADD_WAITER}"
        ),
        guide=tool_words.MAILBOX.guide,
        recipe=tool_words.MAILBOX.recipe,
    )
