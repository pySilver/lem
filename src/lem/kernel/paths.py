"""Where Lem's own files are: the plugin's files the app reads, and Lem's home folder.

An installed app holds the plugin's files in its package, under `lem/data`, at the names they
have in Lem's repository (pyproject.toml), and reads them there, never from the plugin Claude
Code loaded: the texts an agent reads are the texts of the `lem` it runs. A checkout (an
editable install) has no such folder, and its root is the checkout itself.

`root` is the resolved folder, which in a Homebrew install is the keg of one release
(`/opt/homebrew/Cellar/lem/0.4.32/...`), and `brew upgrade` removes that keg. A path a live
session keeps for its life (the `--plugin-dir` of its launch line, the root its standing texts
name, a Codex session's `LEM_HOOK_BIN`) is named through Homebrew's `opt` link instead
(`lasting`), which the upgrade moves to the new keg: Claude Code 2.1.346 keeps a symlinked
`--plugin-dir` as given, as the plugin's root and `CLAUDE_PLUGIN_ROOT`, and runs its hooks by
the link's path, so a session whose link moved and whose old keg went still runs every hook (the
probe of the task live-sessions-take-a-new-release-without-a-stop, 2026-12-13, a live
`claude -p` session whose link moved and whose folder went between two prompts).
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.kernel.errors import Fault, Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping

# This package's parent: src/lem of a checkout, or lem in an installed app's site-packages.
PACKAGE = Path(__file__).resolve().parents[1]
# Homebrew's links to the keg of the installed release, on Apple silicon, then on Intel: an
# upgrade moves the link to the new keg and removes the old keg.
OPT = (Path("/opt/homebrew/opt/lem"), Path("/usr/local/opt/lem"))
# The part of a path that names a Homebrew keg of Lem: `PREFIX/Cellar/lem/VERSION/...`.
KEG = "/Cellar/lem/"


def root(package: Path = PACKAGE) -> Path:
    """The folder of the plugin's files: `lem/data` in an installed app, else the checkout
    that holds the skill `lem`."""
    installed = package / "data"
    if installed.is_dir():
        return installed
    checkout = package.parents[1]
    if (checkout / "skills" / "lem" / "SKILL.md").is_file():
        return checkout
    if not package.is_dir():
        raise Fault(
            f"{replaced(package)}. A board server starts `lem serve ensure` of the installed "
            "Lem by itself, which replaces it, and its log says why when that fails; the "
            "owner runs again a command that failed on it"
        )
    raise Fault(
        f"Lem's files are neither in {installed}, as in an installed Lem, nor in {checkout}, "
        "as in a checkout of Lem's repository: the owner installs Lem again"
    )


def lasting(path: Path, links: tuple[Path, ...] | None = None) -> Path:
    """`path` named through the first of `links` (`OPT`, read at the call, when None) that is a
    link and resolves to a folder holding it, so that an upgrade, which moves the link and
    removes the keg, leaves the name pointing at the same file of the new release; `path`
    itself when no link holds it (a checkout, a uv tool, a build of `main`). The link's name is
    kept as given, never resolved."""
    found = path.resolve()
    for link in OPT if links is None else links:
        if not link.is_symlink():
            continue
        keg = link.resolve()
        if found.is_relative_to(keg):
            return link / found.relative_to(keg)
    return path


def keg_of(package: Path) -> tuple[Path, Path] | None:
    """Homebrew's prefix and the keg that hold the package folder `package`, or None."""
    prefix, keg, rest = str(package).partition(KEG)
    if not keg:
        return None
    version = rest.split("/", 1)[0]
    return Path(prefix), Path(f"{prefix}{KEG}{version}")


def replaced(package: Path) -> str:
    """What happened when the package folder `package` is gone while this process runs from
    it: an update replaced the install (`brew upgrade` removes the keg of the release
    before), which is no broken install."""
    return (
        f"Lem's install at {package} is gone: an update replaced it while this process still "
        "ran from it"
    )


def home(environ: Mapping[str, str]) -> Path:
    """Lem's home folder: `$XDG_CONFIG_HOME/lem` when that is set, else `~/.config/lem`.
    Nothing here makes it."""
    named = environ.get("XDG_CONFIG_HOME", "")
    if not named:
        user = environ.get("HOME") or Path.home()
        return Path(user) / ".config" / "lem"
    if not Path(named).is_absolute():
        raise Refusal(
            "config-home",
            f"XDG_CONFIG_HOME is {named!r}, a relative path, which each folder would read "
            "as another place",
            "set XDG_CONFIG_HOME to an absolute path, or unset it for ~/.config",
        )
    return Path(named) / "lem"
