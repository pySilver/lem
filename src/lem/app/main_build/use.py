"""`lem use main` and `lem use release`: which Lem this Mac runs, written in the switch of Lem's
home folder (`hooks.switch`), and `lem use` alone, which says it.

`lem use main` keeps the path of `uv`, makes Lem's own clone when it is not there, runs the move
(`move.py`), and only then writes `main` into the switch, so that the switch never names a
build that is not whole. `lem use release` writes `release`, whatever the build of `main` is,
so that it works when that build faults. Which board server serves after each is the command's
own step (`cli/use/command.py`), since the board is a part of the command row.
"""

from typing import TYPE_CHECKING

from lem.app.main_build import clone, move
from lem.hooks import switch
from lem.kernel import files, folders, paths
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


class Used(Frozen, frozen=True, kw_only=True):
    """Which Lem this Mac runs: `main` or `release`; for `main`, the build the link `current`
    names, its commit and folder; the move a `lem use main` ran; and what the board server
    said after it."""

    runs: str
    commit: str | None = None
    build: str | None = None
    moved: move.Moved | None = None
    board: str | None = None


def to_main(environ: Mapping[str, str]) -> Used:
    """Make Lem's own build of `main` whole at the tip of `origin/main`, then switch this Mac
    to it."""
    home = folders.home_for_writing(environ)
    clone.kept_uv(home, environ)
    clone.cloned(home, environ)
    done = move.moved(home, environ)
    switched(home, switch.MAIN)
    return Used(runs=switch.MAIN, commit=done.commit, build=done.build, moved=done)


def to_release(environ: Mapping[str, str]) -> Used:
    """Switch this Mac to the release, whatever its build of `main` is."""
    home = folders.home_for_writing(environ)
    switched(home, switch.RELEASE)
    return Used(runs=switch.RELEASE)


def which(environ: Mapping[str, str]) -> Used:
    """Which Lem the switch names now, with the whole build `current` names when there is one."""
    home = str(paths.home(environ))
    build = switch.current_build(home)
    commit = None if build is None else build.rpartition("/")[2]
    return Used(runs=switch.runs(home), commit=commit, build=build)


def switched(home: Path, word: str) -> None:
    """Write `word` into the switch of `home`, whole."""
    files.write_whole(home / switch.RUNS, f"{word}\n".encode())
