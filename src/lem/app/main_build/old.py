"""The removal of old builds of `main`, at the end of each move (the plan
fresh-lem-after-each-merge, "How it holds the load").

A whole build stays for 48 hours after its mark was written, and the three newest whole builds
stay whatever their age: a process that still runs from one, the board server before its
hand-over or a long check, keeps its files, while a session's plugin names the link `current`,
never a build. Both numbers are guesses. A folder with no mark is one that a stopped move left,
since under the move's lock nothing else makes one, so it goes at once. The build `current`
names never goes. A removal that fails is said and left for the next move.
"""

import time
from typing import TYPE_CHECKING

from lem.app.main_build import calls
from lem.hooks import switch
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

NEWEST = 3
HOURS = 48
# Seconds in an hour.
HOUR = 3600
SECONDS = HOURS * HOUR


def marked_at(folder: Path) -> float:
    """When the mark of the build `folder` was written, in seconds of the epoch."""
    return (folder / switch.BUILT).stat().st_mtime


def due(builds: Path, kept: Path, now: float) -> list[Path]:
    """The build folders of `builds` that go: each with no mark, and each whole one past the
    `NEWEST` newest whose mark is older than `HOURS`; never `kept`."""
    folders = [one for one in builds.iterdir() if is_build(one)]
    whole = sorted(filter(is_whole, folders), key=marked_at, reverse=True)
    aged = [one for one in whole[NEWEST:] if older(one, now)]
    cut = [one for one in folders if not is_whole(one)]
    return [one for one in (*cut, *aged) if not one.samefile(kept)]


def older(folder: Path, now: float) -> bool:
    """Whether the mark of the build `folder` is older than `HOURS` at `now`."""
    return now - marked_at(folder) > SECONDS


def is_build(folder: Path) -> bool:
    """Whether `folder` of the builds is a build's folder, not a link or a file."""
    return folder.is_dir() and not folder.is_symlink()


def is_whole(folder: Path) -> bool:
    """Whether the build `folder` holds its mark."""
    return switch.whole(str(folder))


def removed(
    clone: Path, kept: Path, environ: Mapping[str, str]
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Remove the old builds beside the build `kept`: the commits of those that went, and one
    line for each that did not, with why."""
    went: list[str] = []
    left: list[str] = []
    for folder in due(kept.parent, kept, time.time()):
        try:
            calls.dropped(clone, folder, environ)
        except (Refusal, OSError) as error:
            left.append(f"{folder.name}: {error}")
        else:
            went.append(folder.name)
    return tuple(went), tuple(left)
