"""The files whose stamps a board's stream reads, the settings' inputs among them.

The watch stamps them every second: 1,669 files with 454 task folders (the measuring world of
task lighter-board-server, 2026-12-12). So the names of each folder those files are found in
(`tasks/`, `lines/`, the two backlog folders) are kept from one read to the next while the
folder's own stamp stays: an entry made, removed or renamed in a folder moves the folder's
modification time, a folder made again is a new inode, and a change of its mode moves its
change time. The names, and the paths made of them, are read again only then; every file is
stamped at every read. A folder that does not list is kept by nothing and listed again at the
next read, so that one failed listing of `tasks/` costs one read and not every change until the
folder moves.
"""

import re
import threading
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec

from lem.kernel.stamps import digest
from lem.settings.views_kept import files_of
from lem.store.survey import FolderStamp, folder_stamp

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
    from pathlib import Path


SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
# The files of the state folder, then each task folder's, that the board's version reads.
SHARED = ("demo", "forge.json", "inbox.json")
TASK_FILES = ("task.json", "sessions.jsonl", "session-acts.jsonl")
TASKS = "tasks"
BACKLOG = "backlog"
NOTES = ".md"
# The folder of the lines of an open that wait, one file for each pane (`store/open_lines.py`).
LINES = "lines"
PANE_FILE = ".json"
# The files of Lem's home folder that every page reads: the list of workspaces, the record of
# the look at Lem's releases (`release_look.py`), whose hourly write of `asked` also moves a page
# after a change of an install that no record shows, and the record of the update of Lem.
HOME = ("workspaces.json", "release-look.json", "update.json")
# The entry that makes a folder in a task's folder a copy of a repository, which no stamp reads.
CHECKOUT = ".git"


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


def files(state: Path, home: Path) -> Iterable[Path]:
    """The files shared by the pages of this workspace: each task folder's `task.json`,
    `sessions.jsonl` and `session-acts.jsonl`, the state folder's shared files, the file of
    each pane with a line of an open that waits, and its backlog notes, the list of
    workspaces and the records of the look at Lem's releases and of its update, the settings'
    inputs and the repository's backlog notes. A path whose file is
    not there stamps as nothing."""
    yield from LISTINGS.paths(state / TASKS, task_paths)
    for name in SHARED:
        yield state / name
    yield from LISTINGS.paths(state / LINES, panes)
    yield from LISTINGS.paths(state / BACKLOG, notes)
    for name in HOME:
        yield home / name
    yield from files_of(state.parent.parent, home)
    yield from LISTINGS.paths(state.parent.parent / "docs" / BACKLOG, notes)


def task_paths(folder: Path, names: Iterable[str]) -> tuple[Path, ...]:
    """The watched files of each task folder of the folder `tasks/`, whose entries are
    `names`."""
    return tuple(folder / name / one for name in names for one in TASK_FILES)


def panes(folder: Path, names: Iterable[str]) -> tuple[Path, ...]:
    """The file of each pane of the folder `lines/`, whose entries are `names`: not the hidden
    file of a write that has not ended."""
    return tuple(
        folder / name
        for name in names
        if name.endswith(PANE_FILE) and not name.startswith(".")
    )


def notes(folder: Path, names: Iterable[str]) -> tuple[Path, ...]:
    """The notes of a backlog folder whose entries are `names`."""
    return tuple(folder / name for name in names if name.endswith(NOTES))


type Made = Callable[[Path, Iterable[str]], tuple[Path, ...]]
# The watched paths of a folder with the folder's stamp they were made at.
type Listed = tuple[FolderStamp | None, tuple[Path, ...]]


@dataclass
class Listings:
    """The watched paths of each folder, made from its entries, with the folder's stamp they
    were listed at, by the folder's path, for every thread of the process."""

    held: dict[Path, Listed] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def paths(self, folder: Path, made: Made) -> tuple[Path, ...]:
        """The paths `made` gives for the entries of `folder`, listed again when the
        folder's stamp moved; none for a folder that is not there, or that does not list, and
        then kept by nothing. The stamp is read before the list, so an entry made between the
        two moves it again."""
        stamp = folder_stamp(folder)
        with self.lock:
            kept = self.held.get(folder)
        if kept is not None and kept[0] == stamp:
            return kept[1]
        names = () if stamp is None else entries(folder)
        if names is None:
            return ()
        listed = made(folder, names)
        with self.lock:
            self.held[folder] = (stamp, listed)
        return listed


LISTINGS = Listings()


def entries(folder: Path) -> tuple[str, ...] | None:
    """The names of the entries of `folder`, in order; None when it cannot be listed."""
    try:
        return tuple(sorted(entry.name for entry in folder.iterdir()))
    except OSError:
        return None


def task_files(state: Path, slug: str | None) -> Iterable[Path]:
    """Every path of the folder of the open task `slug`: its stamp in an app with no kept
    boards (`look`), and for a request that names no panel of it (`pages/stamps.py`
    `opened`); a panel's own stamp takes only what it reads (`views/previews.py`
    `watched`)."""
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


def look(
    state: Path, home: Path, task: str | None = None, revision: str = ""
) -> ViewStamp:
    """The workspace event ID and the stamp of its open task."""
    return ViewStamp(
        version=digest(files(state, home), revision),
        watched=digest(task_files(state, task)) if task else "",
    )
