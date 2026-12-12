"""Which install of Lem a process runs, and whether it replaces the server that runs (the
design's part 5, "The server's replace rule").

On a Mac with a switch in Lem's home folder (`lem.hooks.switch`), the switch alone decides: the
install it names now, the build of `main` that the link `current` names or, for `release`, an
installed app, replaces a running server of another install, and an install it does not name
replaces none, whatever its release, so that a late `lem serve ensure` of `main` 0.4.30 does not
take the board back from the release 0.4.29 after `lem use release` (the plan
fresh-lem-after-each-merge, task 4, and question 2 of its plan talk). That holds against its own
server too: a server of an install the switch does not name hands its board over by itself
(`handover.py`), and the named install brings the new settings with it, so a stop and a start of
one more unnamed server would buy nothing. Two installed apps that a `release` switch both names
keep the rule below between them, so that they do not take turns.

With no switch file, the rule of before. The same install, the same package folder, keeps the
rule of the proof of concept (`serve.ensure_held`): a server whose settings differ, or whose code
is older than the files of the folder now, is replaced. Another install replaces it only when its
release is higher; at an equal or a lower one it leaves it, so that two installs on one home
folder do not take turns at each start, as they did under the rule before (seen on 2026-11-25).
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
