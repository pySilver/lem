"""The release that Lem's marketplace in Claude Code names, read after `claude plugin
marketplace update lem` and before any `claude plugin update`
(`docs/plans/2026-12-13-board-offers-the-new-release-with-its-changelog.md`, question 3).

Each release passes through a time in which the marketplace already names the new release while
the tap and GitHub do not show it yet (`scripts/release.py`, `AFTER_PUSH`): a plugin installed
then would be newer than the app. The release is the `ref` of the plugin `lem` in
`.claude-plugin/marketplace.json` of the marketplace's clone, which the `installLocation` of its
entry in Claude Code's list of known marketplaces names.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters.claude_plugin import claude_home
from lem.app.update.claude_facts import KNOWN, known_of

if TYPE_CHECKING:
    from collections.abc import Mapping

# The name of Lem's plugin in its marketplace's manifest.
PLUGIN = "lem"


class Ref(msgspec.Struct, kw_only=True):
    """The `ref` of a plugin's source in a marketplace's manifest."""

    ref: str | None = None


class Offered(msgspec.Struct, kw_only=True):
    """One plugin of a marketplace's manifest, by the keys read here."""

    name: str = ""
    source: Ref | str | None = None


class Manifest(msgspec.Struct, kw_only=True):
    """A marketplace's manifest, `.claude-plugin/marketplace.json` of its clone."""

    plugins: tuple[Offered, ...] = ()


def clone_of(environ: Mapping[str, str]) -> Path | None:
    """The clone of Lem's marketplace that the list of known marketplaces names; None when it
    names none or does not read."""
    try:
        known = known_of(claude_home(environ) / KNOWN)
    except OSError, msgspec.DecodeError:
        return None
    place = known.get("installLocation") if isinstance(known, dict) else None
    return Path(place) if isinstance(place, str) else None


def market_ref(environ: Mapping[str, str]) -> str | None:
    """The `ref` that Lem's marketplace names for the plugin `lem` now, in the manifest of its
    clone; None when it names none or does not read."""
    clone = clone_of(environ)
    if clone is None:
        return None
    path = clone / ".claude-plugin" / "marketplace.json"
    try:
        manifest = msgspec.json.decode(path.read_bytes(), type=Manifest)
    except OSError, msgspec.DecodeError:
        return None
    named = (one.source for one in manifest.plugins if one.name == PLUGIN)
    source = next(named, None)
    return source.ref if isinstance(source, Ref) else None
