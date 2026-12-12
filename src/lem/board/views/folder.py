"""The files of a task's folder, for its board: every path in it that is a document of the task,
with its size and time, and the text of each file the board shows as text, read as it is (the
design's part 3, "Prose and artifacts"): its markdown, its logs, its records and its pages, up to
`CAP` bytes each.

A folder is listed in one walk of `os.scandir`, which tells a folder from a file with no `stat`,
and each file is stated once: `is_file()` and then `stat()` on each path made 7,548 `stat` calls
for 3,275 files (the owner's board of 50 tasks, measured 2026-12-01). The panel of the task a
page opens takes the names alone, from `folder_names.py`, and the size and time of a file only
where it shows them (`previews.py`); `listed` gives every file with its facts.

A folder in it that holds `.git` is a copy of a repository that an agent cloned into the task's
folder, and no document of the task: the walk leaves it out. One such clone held 27,178 of a
folder's 27,330 files, and its panel took 6 to 22 s to open (the owner's board, 2026-12-12)."""

import contextlib
import os
from datetime import UTC, datetime
from stat import S_ISREG
from typing import TYPE_CHECKING

from lem.app.sessions import log
from lem.board.views.artifacts import kinds, listing, spots
from lem.board.views.facts import PlanFile, Stat
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from lem.records.work import Plan

# The files of a task's folder that are no document of it: its record, its lock, and Lem's
# acts on its sessions.
OWN = frozenset((tasks.RECORD, tasks.LOCK, log.ACTS))
# The kinds the board shows by link or image only.
UNSHOWN = frozenset((kinds.BINARY, kinds.IMAGE))
# A file over this many bytes is listed with no text: the page draws each file it shows, and a
# review tool's log can be megabytes. A guess, not a measurement (`artifacts.CAP` on `main`).
CAP = 300_000

# The entry that makes a folder of the walk a copy of a repository, which the walk leaves out.
CHECKOUT = ".git"

# A folder of the walk, and the path in the task's folder that its files' paths begin with.
type Room = tuple[str, str]


def listed(folder: Path) -> tuple[Stat, ...]:
    """Every regular file under the task's folder, a link to one too, with its size and time,
    by its path in it, in order; none when the folder is not there. A link to a folder is not
    followed, and a folder in it that holds `.git` is not listed."""
    found: list[Stat] = []
    rooms: list[Room] = [(str(folder), "")]
    while rooms:
        found.extend(filter(None, room(*rooms.pop(), rooms)))
    return tuple(sorted(found, key=lambda stat: stat.path))


def room(path: str, prefix: str, rooms: list[Room]) -> Iterator[Stat | None]:
    """The documents of one folder of the walk, each stated once (None for one that is no
    regular file); each folder in it goes on `rooms`. A folder or an entry that does not read
    is left out (one whose type takes an `lstat` that a folder with no search access refuses),
    as `Path.rglob` and `is_file()` left it out, and so is a folder below the task's that holds
    `.git`, with all in it."""
    try:
        entries = list(os.scandir(path))
    except OSError:
        return
    if prefix and any(entry.name == CHECKOUT for entry in entries):
        return
    for entry in entries:
        name = f"{prefix}{entry.name}"
        with contextlib.suppress(OSError):
            if entry.is_dir(follow_symlinks=False):
                rooms.append((entry.path, f"{name}/"))
            elif name not in OWN:
                yield stat_of(entry, name)


type Prose = tuple[tuple[str, str], ...]


def prose_of(folder: Path, files: tuple[str, ...]) -> Prose:
    """The text of each previewable file of the folder, by its path; a file that does not read
    is left out."""
    names = (
        name
        for name in files
        if listing.listed(name) and kinds.kind_of(name) not in UNSHOWN
    )
    found = ((name, text_of(folder, name)) for name in names)
    return tuple((name, text) for name, text in found if text is not None)


def text_of(folder: Path, name: str) -> str | None:
    """The text of a file within its folder, up to `CAP` bytes."""
    path = (folder / name).resolve()
    if not path.is_relative_to(folder.resolve()):
        return None
    stat = stat_of(path, name)
    if stat is None or stat.size > CAP:
        return None
    try:
        body = path.read_bytes()
    except OSError:
        return None
    errors = "strict" if name == spots.CRITERIA_DOC else "replace"
    try:
        return None if b"\x00" in body else body.decode(errors=errors)
    except UnicodeDecodeError:
        return None


def head_of(folder: Path, name: str, size: int) -> bytes | None:
    """The first `size` bytes of a regular file within its folder, or None when it does not
    read."""
    path = (folder / name).resolve()
    if not path.is_relative_to(folder.resolve()):
        return None
    if stat_of(path, name) is None:
        return None
    try:
        with path.open("rb") as stream:
            return stream.read(size)
    except OSError:
        return None


def stat_of(path: Path | os.DirEntry[str], name: str) -> Stat | None:
    """A regular file's facts, a link's to one too, with its name relative to the folder that
    holds it; a walk's entry gives the `stat` it keeps."""
    try:
        found = path.stat()
    except OSError:
        return None
    if not S_ISREG(found.st_mode):
        return None
    changed = datetime.fromtimestamp(found.st_mtime, tz=UTC)
    return Stat(path=name, size=found.st_size, changed=changed)


def plan_of(worktree: Path, plan: Plan | None) -> PlanFile | None:
    """The recorded plan of the task, in its own worktree."""
    if plan is None or not (worktree / ".git").exists():
        return None
    path = (worktree / plan.path).resolve()
    if not path.is_relative_to(worktree.resolve()):
        return None
    stat = stat_of(path, plan.path)
    if stat is None or not stat.size:
        return None
    return PlanFile(stat=stat, text=None)
