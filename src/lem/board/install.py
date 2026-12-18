"""Decide which install may replace the board server. With a switch (`lem.hooks.switch`), only the
named install may take the board. A late start of another build cannot take it back. An unnamed
server hands over by itself (`handover.py`).

Without a switch, or between two installed apps the release switch names, replace the same
package folder's server for changed settings or newer files. Another folder wins only at a
higher release so two installs sharing a home do not take turns (seen on 2026-11-25).
"""

import os
from pathlib import Path
from typing import TYPE_CHECKING

from lem.board.facts import Install
from lem.hooks import switch
from lem.kernel import paths, release

if TYPE_CHECKING:
    from collections.abc import Mapping

BUILD_COMMIT = "build-commit"
# The package folder of a build of `main`, under the build's folder.
BUILD_PACKAGE = "src/lem"


def stamp(package: Path) -> int:
    """The newest change time of the package's modules, in ns: an edit of a checkout, or a
    new install into the same folder, moves it."""
    found = (module.stat().st_mtime_ns for module in package.rglob("*.py"))
    return max(found, default=0)


def commit_of(package: Path) -> str | None:
    """The commit a build wrote into the package folder `package`, None for a checkout."""
    try:
        return (package / BUILD_COMMIT).read_text(encoding="utf-8").strip() or None
    except FileNotFoundError:
        return None


def install_of(package: Path = paths.PACKAGE) -> Install:
    """The install whose package folder is `package`, read once by each process at its start,
    so that a server keeps the install it started from whatever an update writes later."""
    commit = commit_of(package)
    return Install(
        version=release.running(),
        commit=commit,
        package=str(package.resolve()),
        stamp=None if commit else stamp(package),
    )


def switched(environ: Mapping[str, str]) -> str | None:
    """Lem's home folder of `environ` when it holds a switch file, else None: a Mac that never
    ran `lem use`, or an `XDG_CONFIG_HOME` that `kernel.paths.home` refuses."""
    folder = switch.home(environ)
    if folder is None or not (Path(folder) / switch.RUNS).is_file():
        return None
    return folder


def unnamed(package: str, environ: Mapping[str, str]) -> str | None:
    """Why the install whose package folder is `package` is not the one that the switch of
    Lem's home folder of `environ` names now; None when it is, or with no switch file."""
    folder = switched(environ)
    if folder is None:
        return None
    said = f"the switch {folder}/{switch.RUNS} names"
    if switch.runs(folder) == switch.MAIN:
        return unnamed_by_main(package, folder, said)
    if (Path(package) / "data").is_dir():
        return None
    return f"{said} the installed release"


def unnamed_by_main(package: str, folder: str, said: str) -> str | None:
    """`unnamed` for a switch that says `main`: the package must be `src/lem` of the build the
    link `current` of the home folder `folder` names, compared by real paths."""
    build = switch.current_build(folder)
    if build is None:
        return f"{said} main, and the link current names no whole build"
    named = os.path.realpath(f"{build}/{BUILD_PACKAGE}")
    if os.path.realpath(package) == named:
        return None
    return f"{said} main, and the link current names the build {build}"


def replaces(mine: Install, theirs: Install, *, settings_differ: bool) -> bool:
    """Whether the install `mine` replaces a running server of the install `theirs`, by the
    switch of Lem's home folder of this process when there is one."""
    if switched(os.environ) is not None:
        return named_replaces(mine, theirs, settings_differ=settings_differ)
    if mine.package != theirs.package:
        return release.newer(mine.version, theirs.version)
    return settings_differ or mine != theirs


def named_replaces(mine: Install, theirs: Install, *, settings_differ: bool) -> bool:
    """`replaces` on a Mac with a switch: only the install it names replaces, and it replaces
    any install it does not name; between two installs it names, the rule of before."""
    if unnamed(mine.package, os.environ) is not None:
        return False
    if mine.package == theirs.package:
        return settings_differ or mine != theirs
    if unnamed(theirs.package, os.environ) is None:
        return release.newer(mine.version, theirs.version)
    return True
