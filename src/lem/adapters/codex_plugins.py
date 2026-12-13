"""Ask Codex which copy of Lem's hooks it will run in this checkout, and whether it runs the two
that a Codex lead needs.

The app-server reports each installed hook's source path and trust after all configuration
layers, including project policy. An installed plugin can have disabled or untrusted hooks.
Only the reviewed SessionStart hook can put the task and its native session on record, and only
the PreToolUse `reach` hook holds the reach rule and the load fence of the lead's `apply_patch`
and shell (`hooks/codex.json`). The `serve` and `corrections` hooks guard nothing a task needs, so
a launch does not require them; `lem doctor` has a row for each event.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import codex_server
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Mapping

PLUGIN = "lem@lem"
# The trust of a hook that Codex runs: one the owner trusted, or one a managed setting brings.
RUNS = frozenset(("trusted", "managed"))


class Hook(Frozen, frozen=True, kw_only=True, rename="camel"):
    """The parts of a discovered hook needed to identify the installed plugin."""

    command: str = ""
    event_name: str
    plugin_id: str | None = None
    enabled: bool
    trust_status: str
    source_path: str


class Entry(Frozen, frozen=True, kw_only=True):
    """The hooks that Codex discovered for one requested checkout."""

    hooks: tuple[Hook, ...]


class Discovered(Frozen, frozen=True, kw_only=True):
    """The result of hooks/list."""

    places: tuple[Entry, ...] = msgspec.field(name="data")


class Manifest(Frozen, frozen=True, kw_only=True):
    """The installed Codex manifest."""

    name: str
    version: str


def discovered(cwd: Path, environ: Mapping[str, str]) -> Discovered:
    """The hooks that this checkout can actually use."""
    answer = codex_server.query(cwd, environ, "hooks/list", {"cwds": [str(cwd)]})
    return msgspec.json.decode(answer, type=Discovered)


def lem_hook(listed: Discovered, event: str, name: str) -> Hook | None:
    """Lem's hook of `event` that runs `hooks/run NAME`, as Codex lists it; None when it is not
    listed."""
    return next(
        (
            hook
            for entry in listed.places
            for hook in entry.hooks
            if hook.plugin_id == PLUGIN
            and hook.event_name == event
            and hook.command.endswith(f" {name}")
        ),
        None,
    )


def runs(hook: Hook | None) -> bool:
    """Whether Codex runs `hook`: listed, on, and trusted by the owner or a managed setting."""
    return hook is not None and hook.enabled and hook.trust_status in RUNS


def session_start(listed: Discovered) -> Hook:
    """Lem's SessionStart hook, which Codex trusts and runs."""
    hook = lem_hook(listed, "sessionStart", "session-start")
    if hook is None:
        raise Refusal(
            "codex-plugin-missing",
            "Codex did not list Lem's SessionStart hook",
            "the owner installs lem@lem from the Lem marketplace and enables it",
        )
    if not runs(hook):
        raise Refusal(
            "codex-hook-untrusted",
            "Codex will skip Lem's SessionStart hook",
            "the owner opens /hooks in Codex and reviews and enables Lem's hook",
        )
    return hook


def installed(cwd: Path, environ: Mapping[str, str]) -> Path:
    """Find the effective Lem plugin whose SessionStart hook and PreToolUse `reach` hook Codex
    trusts and runs."""
    try:
        listed = discovered(cwd, environ)
    except (OSError, msgspec.DecodeError) as error:
        raise Refusal(
            "codex-unreadable",
            str(error),
            "the owner checks codex app-server --help and tries again",
        ) from error
    hook = session_start(listed)
    if not runs(lem_hook(listed, "preToolUse", "reach")):
        raise Refusal(
            "codex-reach-hook-off",
            (
                "Codex will not run Lem's PreToolUse hook, which holds the reach rule and the "
                "load fence of each write and shell command of the lead"
            ),
            (
                "the owner opens /hooks in Codex and trusts and enables Lem's PreToolUse hook, "
                "or installs lem@lem again when /hooks does not list it"
            ),
        )
    return Path(hook.source_path).parent.parent


def version(folder: Path) -> str:
    """The version of the Codex plugin that owns the hook."""
    manifest = folder / ".codex-plugin" / "plugin.json"
    try:
        found = msgspec.json.decode(manifest.read_bytes(), type=Manifest)
    except (OSError, msgspec.DecodeError) as error:
        raise Refusal(
            "codex-plugin-unreadable",
            f"cannot read {manifest}: {error}",
            "the owner installs lem@lem again",
        ) from error
    if found.name != "lem":
        raise Refusal(
            "codex-plugin-unreadable",
            f"{manifest} names {found.name}",
            "the owner installs lem@lem again",
        )
    return found.version
