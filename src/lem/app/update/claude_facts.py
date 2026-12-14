"""Lem's plugin in Claude Code, as the update of Lem reads it: each install of `lem@lem` in the
list of the profile's folder that the `claude` steps use (`CLAUDE_CONFIG_DIR`, else `~/.claude`,
`adapters/claude_plugin.claude_home`), never `~/.claude` alone; and the release that Lem's
marketplace names after `claude plugin marketplace update lem`.

An install's version is its folder's manifest, else its row's `version`
(`adapters/claude_installs.release`). Its source is judged as `lem uninstall` judges it
(`adapters/lems_source.held_by`): the machine's entry `lem` of the list of known marketplaces, and
the scope's own declaration. A list or a settings file that does not read is `Unread`, with its
path: the update refuses rather than leave an install out with no word.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import claude_installs, lems_source
from lem.adapters.claude_plugin import PLUGIN, claude_home
from lem.kernel import fence
from lem.model.update.facts import FOR_USER, Claude

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

type Environ = Mapping[str, str]

LISTED = Path("plugins") / "installed_plugins.json"
KNOWN = Path("plugins") / "known_marketplaces.json"
MARKET = "lem"
PROJECTS = frozenset(("project", "local"))


class Unread(Exception):
    """A file of Claude Code's that does not read; its words say which and why."""


def entries(claude: Path) -> tuple[claude_installs.Entry, ...]:
    """The rows of `lem@lem` in Claude Code's list in its folder `claude`; none with no list."""
    path = claude / LISTED
    fence.inside_test_root(path)
    try:
        listed = msgspec.json.decode(path.read_bytes(), type=claude_installs.Listed)
    except FileNotFoundError:
        return ()
    except (OSError, msgspec.DecodeError) as error:
        raise Unread(
            f"Claude Code's list of plugins {path} does not read: {error}"
        ) from error
    return tuple(listed.plugins.get(PLUGIN, ()))


def source_of(entry: object) -> object:
    """The `source` of a marketplace's entry; None when it has none."""
    return entry.get("source") if isinstance(entry, dict) else None


def settings_of(claude: Path, scope: str, folder: str) -> Path:
    """The settings file of `scope` in `folder`: the user's in Claude Code's folder `claude`."""
    if scope in FOR_USER:
        return claude / "settings.json"
    named = "settings.local.json" if scope == "local" else "settings.json"
    return Path(folder) / ".claude" / named


def entry_in(path: Path, read: Callable[[Path], object]) -> object:
    """What `read` gives of the file at `path`; `Unread` when the file does not read."""
    try:
        return read(path)
    except (OSError, msgspec.DecodeError) as error:
        raise Unread(f"Claude Code's file {path} does not read: {error}") from error


def known_of(path: Path) -> object:
    """The entry `lem` of the list of known marketplaces at `path`."""
    return lems_source.object_of(path).get(MARKET)


def sources(claude: Path, scope: str, folder: str) -> tuple[object, ...]:
    """The source of each entry the items of `scope` in `folder` can come from: the machine's
    known entry `lem`, and the scope's own declaration."""
    known = entry_in(claude / KNOWN, known_of)
    declared = entry_in(settings_of(claude, scope, folder), lems_source.declared)
    found = (one for one in (known, declared) if one is not None)
    return tuple(source_of(one) for one in found)


def release_of(
    entry: claude_installs.Entry, scope: str, project: str | None
) -> str | None:
    """The release of the row `entry`: its folder's manifest, else its version."""
    found = claude_installs.Install(
        key=PLUGIN,
        scope=scope,
        project=project,
        folder=entry.folder,
        version=entry.version,
    )
    return claude_installs.release(found)


def folder_of(entry: claude_installs.Entry, home: str) -> str | None:
    """The folder the update of the row `entry` runs in: the home folder `home` for the user,
    its project for a project; None for a row of no known scope."""
    if entry.scope in FOR_USER:
        return home
    if entry.scope in PROJECTS and entry.project:
        return entry.project
    return None


def install_of(
    entry: claude_installs.Entry, claude: Path, home: str, lem: str
) -> Claude | None:
    """The fact of one row of `lem@lem`; None for a row of no known scope."""
    folder = folder_of(entry, home)
    if folder is None or entry.scope is None:
        return None
    scope = entry.scope
    there = Path(folder).is_dir()
    other = lems_source.held_by(sources(claude, scope, folder), lem) if there else ""
    project = None if scope in FOR_USER else folder
    return Claude(
        scope=scope,
        folder=folder,
        there=there,
        version=release_of(entry, scope, project),
        other=other or None,
    )


def claude_of(environ: Environ, lem: str) -> tuple[Claude, ...]:
    """Each install of `lem@lem` in Claude Code's list of `environ`'s profile, with Lem's own
    GitHub repository `lem` to judge its source; `Unread` when a file does not read."""
    claude = claude_home(environ)
    home = environ.get("HOME") or str(Path.home())
    found = (install_of(entry, claude, home, lem) for entry in entries(claude))
    return tuple(one for one in found if one is not None)


def matches(entry: claude_installs.Entry, scope: str, folder: str | None) -> bool:
    """Whether the row `entry` is the install of `scope` in `folder` (None: the user's)."""
    if entry.scope != scope:
        return False
    return folder is None or entry.project == folder


def now(environ: Environ, scope: str, folder: str | None) -> str | None:
    """The version that Claude Code's list names now for the install of `scope` in `folder`
    (None: the user's); None when it lists none."""
    listed = entries(claude_home(environ))
    found = (one for one in listed if matches(one, scope, folder))
    entry = next(found, None)
    return None if entry is None else release_of(entry, scope, folder)
