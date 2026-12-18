"""Lem in Codex, as the update of Lem reads it: what Codex lists at that moment, never an earlier
record, and the mark of a half-done update of Codex (`docs/plans/2026-12-13-board-offers-the-new-
release-with-its-changelog.md`, questions 2, 7 and 14).

No `codex` program on the search path is no Lem in Codex. A list that does not read, from a
program that is there, is `codex_lists.Unread`. A plugin `lem@lem` or a marketplace `lem` whose
source does not name Lem's own GitHub repository (`lems_source.repository_at`) is a fork's, which
the update leaves.

The mark, `codex-half.json` in Lem's home folder, is written before the first Codex step runs and
removed only when `codex plugin add lem@lem` ends with Codex listing it at the target: between
`codex plugin marketplace remove lem` and that add, Codex lists no Lem, and the mark keeps that
install behind, so the notice stays up and the next update runs its steps again.
"""

import shutil
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import codex_lists, lems_source
from lem.kernel import clock, files
from lem.model.update.facts import Codex
from lem.records.base import Moment

if TYPE_CHECKING:
    from collections.abc import Mapping

type Environ = Mapping[str, str]

PROGRAM = "codex"
PLUGIN = "lem@lem"
MARKET = codex_lists.MARKET
HALF = "codex-half.json"


class Half(msgspec.Struct, frozen=True, kw_only=True):
    """The mark of a half-done update of Codex: the release it was taking, and when."""

    target: str
    written: Moment


def program_of(environ: Environ) -> Path | None:
    """The `codex` first on the search path of `environ`; None with none."""
    found = shutil.which(PROGRAM, path=environ.get("PATH", ""))
    return Path(found) if found else None


def other_of(source: codex_lists.Source | None, lem: str) -> str | None:
    """Why the marketplace's source `source` is not Lem's own GitHub repository `lem`; None when
    it is."""
    if source is None:
        return f"Codex names no source of its marketplace {MARKET}"
    named = lems_source.repository_at(source.source)
    if named is not None and named.lower() == lem.lower():
        return None
    return (
        f"the source {source.source} of Codex's marketplace {MARKET} is not Lem's own GitHub "
        f"repository {lem}"
    )


def others(
    plugin: codex_lists.Listed | None,
    market: codex_lists.Market | None,
    lem: str,
    *,
    half: bool,
) -> str | None:
    """Why Lem in Codex is a fork's: the source of the plugin's marketplace or of the
    marketplace `lem` that is not Lem's; None when each that is there is Lem's. A plugin whose
    marketplace names no source counts as Lem's while the mark stands, since the update
    removed that marketplace."""
    found = []
    if plugin is not None and not (half and plugin.marketplace_source is None):
        found.append(other_of(plugin.marketplace_source, lem))
    if market is not None:
        found.append(other_of(market.marketplace_source, lem))
    return next((one for one in found if one is not None), None)


def lems_of(plugins: codex_lists.Plugins) -> codex_lists.Listed | None:
    """The installed `lem@lem` of Codex's list; None when it lists none."""
    found = (one for one in plugins.installed if one.plugin_id == PLUGIN)
    return next((one for one in found if one.installed), None)


def codex_of(environ: Environ, home: Path, lem: str) -> Codex | None:
    """Lem in Codex as Codex lists it now, with the mark in Lem's home folder `home`; None with
    no `codex` program; `codex_lists.Unread` when a list does not read."""
    program = program_of(environ)
    if program is None:
        return None
    plugin = lems_of(codex_lists.plugins(program, environ))
    markets = codex_lists.markets(program, environ).marketplaces
    market = next((one for one in markets if one.name == MARKET), None)
    half = stands(home)
    return Codex(
        listed=plugin is not None,
        version=None if plugin is None else plugin.version,
        market=market is not None,
        other=others(plugin, market, lem, half=half),
        half=half,
    )


def now(environ: Environ) -> str | None:
    """The version of `lem@lem` that Codex lists now; None when it lists none or its list does
    not read."""
    program = program_of(environ)
    if program is None:
        return None
    try:
        plugin = lems_of(codex_lists.plugins(program, environ))
    except codex_lists.Unread:
        return None
    return None if plugin is None else plugin.version


def stands(home: Path) -> bool:
    """Whether the mark of a half-done update of Codex stands in Lem's home folder `home`."""
    return (home / HALF).is_file()


def marked(home: Path, target: str) -> None:
    """Write the mark of a half-done update of Codex to `target`."""
    mark = Half(target=target, written=clock.now())
    files.write_whole(home / HALF, msgspec.json.encode(mark))


def unmarked(home: Path) -> None:
    """Remove the mark: Codex lists Lem at the target."""
    (home / HALF).unlink(missing_ok=True)
