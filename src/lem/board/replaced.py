"""Detect a replaced board install and find a command that survives the update. A missing package
or Python library, a changed release in place or a moved Homebrew link can strand the server. On
2026-11-27 Lem 0.4.1 lost notifications and then duties after the upgrade to 0.4.2. `stale` lets
another process replace such a server at any release.

Use Homebrew's `PREFIX/opt/lem/bin/lem` for a keg. From a build of `main` use the installed app
on the search path (`lem.hooks.other.installed_command`) so the launcher follows the switch
instead of starting the old build. Else use the command beside the server's Python.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.board import install
from lem.hooks import other, switch
from lem.kernel import paths, release
from lem.kernel.errors import Fault

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.board.facts import Facts

LEM = "lem"
OPT = Path("opt") / LEM
COMMAND = Path("bin") / LEM


def moved(package: Path) -> str | None:
    """Why Homebrew's `opt/lem` names another keg than the one of `package`, or None."""
    found = paths.keg_of(package)
    if found is None:
        return None
    prefix, keg = found
    opt = prefix / OPT
    if not opt.exists() or opt.resolve() == keg.resolve():
        return None
    return f"{opt} names {opt.resolve()} now"


def missing(package: Path, stdlib: Path) -> str | None:
    """Which of the server's two folders an update removed: its Python's standard library
    `stdlib`, or its package folder `package`; None when both are there."""
    if not stdlib.is_dir():
        return f"the standard library of its Python, {stdlib}, is gone"
    if not package.is_dir():
        return f"its package folder {package} is gone"
    return None


def replaced(
    version: str, commit: str | None, package: Path, stdlib: Path
) -> str | None:
    """Why the install of release `version` and build `commit`, whose package folder is
    `package` and whose Python's standard library is in `stdlib`, is no longer the one
    installed; None while it is."""
    gone = missing(package, stdlib)
    if gone is not None:
        return gone
    try:
        now = release.named(paths.root(package))
    except Fault as error:
        return str(error)
    if now != version:
        return f"its package folder {package} holds Lem {now} now"
    built = install.commit_of(package)
    if built != commit:
        return f"its package folder {package} holds the build {built} of Lem {now} now"
    return moved(package)


def successor(
    package: Path, executable: Path, environ: Mapping[str, str]
) -> Path | None:
    """The installed Lem's `lem` by a path an update keeps: Homebrew's for a keg; for a build
    of `main`, the first installed app's `lem` on the search path of `environ`, or None with
    none; else the one beside the Python `executable`."""
    found = paths.keg_of(package)
    if found is not None:
        return found[0] / OPT / COMMAND
    if switch.package_build(str(package), environ) is not None:
        return installed_on_path(environ)
    return executable.parent / LEM


def installed_on_path(environ: Mapping[str, str]) -> Path | None:
    """The first `lem` on the search path of `environ` that is an installed app's, or None."""
    folders = (folder for folder in environ.get("PATH", "").split(":") if folder)
    commands = (Path(folder) / LEM for folder in folders)
    return next((path for path in commands if other.installed_command(str(path))), None)


def stale(found: Facts) -> str | None:
    """Why the running server `found` serves from an install that is no longer the one
    installed, whatever its release: it says so itself, its package folder is gone, or
    Homebrew's `opt/lem` names another keg; None when none of these holds."""
    if found.replaced is not None:
        return found.replaced
    package = Path(found.install.package)
    if not package.is_dir():
        return f"its package folder {package} is gone"
    return moved(package)
