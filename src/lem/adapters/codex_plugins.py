"""Ask Codex which copy of Lem's SessionStart hook it will run in this checkout.

The app-server reports the installed hook's source path and trust after all configuration
layers, including project policy. An installed plugin can have disabled or untrusted hooks.
Only the reviewed hook can put the task and its native session on record.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import codex_server
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Mapping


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


def installed(cwd: Path, environ: Mapping[str, str]) -> Path:
    """Find the effective Lem plugin with a trusted SessionStart hook."""
    try:
        listed = discovered(cwd, environ)
    except (OSError, msgspec.DecodeError) as error:
        raise Refusal(
            "codex-unreadable",
            str(error),
            "the owner checks codex app-server --help and tries again",
        ) from error
    matches = (
        hook
        for entry in listed.places
        for hook in entry.hooks
        if hook.plugin_id == "lem@lem"
        and hook.event_name == "sessionStart"
        and hook.command.endswith(" session-start")
    )
    hook = next(matches, None)
    if hook is None:
        raise Refusal(
            "codex-plugin-missing",
            "Codex did not list Lem's SessionStart hook",
            "the owner installs lem@lem from the Lem marketplace and enables it",
        )
    if not hook.enabled or hook.trust_status not in {"trusted", "managed"}:
        raise Refusal(
            "codex-hook-untrusted",
            "Codex will skip Lem's SessionStart hook",
            "the owner opens /hooks in Codex and reviews and enables Lem's hook",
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
