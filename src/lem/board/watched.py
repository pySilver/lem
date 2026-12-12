"""The files whose stamps a board's stream reads, the settings' inputs among them.

The watch stamps them every second: 1,669 files with 454 task folders (the measuring world of
task lighter-board-server, 2026-12-12). So the names of each folder those files are found in
(`tasks/`, the two backlog folders) are kept from one read to the next while the folder's own
stamp stays: an entry made, removed or renamed in a folder moves the folder's modification
time, and a folder made again is a new inode. The names, and the paths made of them, are read
again only then; every file is stamped at every read.
"""

import contextlib
import hashlib
import re
import stat
import threading
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec

from lem.settings import places

if TYPE_CHECKING:
    import os
    from collections.abc import Callable, Iterable
    from pathlib import Path


SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DIGITS = 16
# The files of the state folder, then each task folder's, that the board's version reads.
SHARED = ("demo", "forge.json", "inbox.json")
TASK_FILES = ("task.json", "sessions.jsonl", "session-acts.jsonl")
TASKS = "tasks"
BACKLOG = "backlog"
NOTES = ".md"
# The list of workspaces.
HOME = ("workspaces.json",)
# The files git keeps that name the branch the main checkout is on and origin's default branch,
# which say whose copy of the team's settings counts (`settings/base.py`).
GIT_HEADS = ("HEAD", "refs/remotes/origin/HEAD")
# The entry that makes a folder in a task's folder a copy of a repository, which no stamp reads.
CHECKOUT = ".git"

type Stamp = tuple[str, int, int, int]


class ViewStamp(msgspec.Struct, frozen=True):
    """The workspace version and the changes only an open stream compares."""

    version: str
    watched: str

    @property
    def rendered(self) -> str:
        """The token of the page as drawn, including the selected task's files."""
        return f"{self.version}.{self.watched}" if self.watched else self.version

    def with_live(self, revision: str) -> ViewStamp:
        """Account for the terminal and base tree alongside the file stamps."""
        if not revision:
            return self
        version = digest((), f"{self.version}:{revision}")
        return ViewStamp(version=version, watched=self.watched)


def stamped(path: Path) -> Stamp | None:
    """A file's name, inode, size and change time, through a link: a whole write
    (`files.write_whole`) writes at a link's target, so the stamp of the link itself would not
    move. A link whose target is gone or cannot be reached is stamped as the link."""
    with contextlib.suppress(FileNotFoundError, NotADirectoryError):
        facts = followed(path)
        return (str(path), facts.st_ino, facts.st_size, facts.st_mtime_ns)
    return None


def followed(path: Path) -> os.stat_result:
    """The facts of `path` through a link, or of the link itself when its target is gone or
    cannot be reached (a loop of links)."""
    try:
        return path.stat()
    except OSError:
        return path.lstat()


def files(state: Path, home: Path) -> Iterable[Path]:
    """The files shared by the pages of this workspace: each task folder's `task.json`,
    `sessions.jsonl` and `session-acts.jsonl`, the state folder's shared files and backlog
    notes, the list of workspaces, the settings' inputs and the repository's backlog notes.
    A path whose file is not there stamps as nothing."""
    yield from LISTINGS.paths(state / TASKS, task_paths)
    for name in SHARED:
        yield state / name
    yield from LISTINGS.paths(state / BACKLOG, notes)
    for name in HOME:
        yield home / name
    yield from settings_files(state.parent.parent, home)
    yield from LISTINGS.paths(state.parent.parent / "docs" / BACKLOG, notes)


def task_paths(folder: Path, names: Iterable[str]) -> tuple[Path, ...]:
    """The watched files of each task folder of the folder `tasks/`, whose entries are
    `names`."""
    return tuple(folder / name / one for name in names for one in TASK_FILES)


def notes(folder: Path, names: Iterable[str]) -> tuple[Path, ...]:
    """The notes of a backlog folder whose entries are `names`."""
    return tuple(folder / name for name in names if name.endswith(NOTES))


type FolderStamp = tuple[int, int] | None
type Made = Callable[[Path, Iterable[str]], tuple[Path, ...]]
# The watched paths of a folder with the folder's stamp they were made at.
type Listed = tuple[FolderStamp, tuple[Path, ...]]


@dataclass
class Listings:
    """The watched paths of each folder, made from its entries, with the folder's stamp they
    were listed at, by the folder's path, for every thread of the process."""

    held: dict[Path, Listed] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def paths(self, folder: Path, made: Made) -> tuple[Path, ...]:
        """The paths `made` gives for the entries of `folder`, listed again when the
        folder's stamp moved; none for a folder that is not there. The stamp is read before
        the list, so an entry made between the two moves it again."""
        stamp = folder_stamp(folder)
        with self.lock:
            kept = self.held.get(folder)
        if kept is not None and kept[0] == stamp:
            return kept[1]
        listed = () if stamp is None else made(folder, entries(folder))
        with self.lock:
            self.held[folder] = (stamp, listed)
        return listed


LISTINGS = Listings()


def folder_stamp(folder: Path) -> FolderStamp:
    """A folder's inode and modification time, through a link; None when it is no folder."""
    try:
        facts = folder.stat()
    except OSError:
        return None
    if not stat.S_ISDIR(facts.st_mode):
        return None
    return facts.st_ino, facts.st_mtime_ns


def entries(folder: Path) -> tuple[str, ...]:
    """The names of the entries of `folder`, in order; none when it cannot be listed."""
    try:
        return tuple(sorted(entry.name for entry in folder.iterdir()))
    except OSError:
        return ()


def settings_files(checkout: Path, home: Path) -> Iterable[Path]:
    """The files the settings' load reads (`settings/base.py`, `settings/reading.py`): the
    branch the main checkout is on, origin's default branch, and the four settings files."""
    for name in GIT_HEADS:
        yield checkout / ".git" / name
    yield checkout / places.TEAM
    yield checkout / places.LOCAL
    yield places.path_of(places.Scope.home, home)
    yield places.path_of(places.Scope.machine, home)


def task_files(state: Path, slug: str | None) -> Iterable[Path]:
    """The additional files watched when a task is open."""
    if slug and SLUG.fullmatch(slug):
        task = state / "tasks" / slug
        if not task.is_symlink():
            yield from documents(task)


def documents(folder: Path) -> Iterable[Path]:
    """Every path under a task's folder, its folders too, but none in a folder below it that
    holds `.git`: a copy of a repository an agent cloned there, which the board does not read
    (`views/folder.py`). A link to a folder is not followed."""
    for top, rooms, names in folder.walk():
        if top != folder and CHECKOUT in {*rooms, *names}:
            rooms.clear()
            continue
        yield from (top / name for name in (*rooms, *names))


def digest(paths: Iterable[Path], revision: str = "") -> str:
    """A version of the files and the results of the owner's acts."""
    found = sorted(filter(None, map(stamped, paths)))
    shown = repr((found, revision))
    return hashlib.sha256(shown.encode()).hexdigest()[:DIGITS]


def look(
    state: Path, home: Path, task: str | None = None, revision: str = ""
) -> ViewStamp:
    """The workspace event ID and the stamp of its open task."""
    return ViewStamp(
        version=digest(files(state, home), revision),
        watched=digest(task_files(state, task)) if task else "",
    )
