"""The names of the files of a task's folder, as the panel of the task a page opens lists them,
with the stamp of each folder they were listed from (`previews.py`, and `pages/stamps.py`, which
stamps the open task by `previews.watched`).

The panel shows which files the folder holds: their count on the tab Artifacts, the list of all
of them, and each link to a file the folder holds. A file made, removed or renamed in a folder
moves that folder's modification time, and a folder made again is a new inode, so the stamps of
the folders prove the names unchanged: a folder is listed again only when its stamp moved, and
the walk reads no file's own facts. A folder that does not list is kept by nothing, and listed
again at the next walk. The files whose text or facts the panel reads are stamped one by one
(`previews.wanted_of`).

The walk takes the paths `folder.py` takes for a task's documents: none in a folder below the
task's that holds `.git`, a copy of a repository an agent cloned there; no link to a folder
followed; and not the task's own record, lock and acts. The panel of
`codex-can-drive-a-task-twin` in the measuring world of task lighter-board-server holds 3,407
files in 266 folders (`find -type f`, `find -type d`, 2026-12-12).
"""

import contextlib
import os
import threading
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.board.views.folder import CHECKOUT, OWN
from lem.kernel.stamps import Stamp, stamped

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True, slots=True)
class Room:
    """One folder as it was listed: its stamp, read before the list (None when it is not
    there or does not list), the names of its files and of its folders, and whether it holds
    `.git`."""

    stamp: Stamp | None
    files: tuple[str, ...] = ()
    rooms: tuple[str, ...] = ()
    checkout: bool = False


@dataclass(frozen=True, slots=True)
class Walked:
    """The paths of a task folder's files, in order, and the stamp of each folder of the
    walk (None for one that was not there or did not list)."""

    files: tuple[str, ...]
    stamps: tuple[Stamp | None, ...]


@dataclass
class Trees:
    """The folders of each task folder as last listed, by the task folder's path and by each
    folder's path in it (`""` for the task folder, else ending in `/`), for every thread of
    the process."""

    held: dict[Path, dict[str, Room]] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def walked(self, folder: Path) -> Walked:
        """The files of the task folder `folder` and the stamps of its folders: each folder
        stamped now, and listed again only when its stamp moved. A folder that the walk no
        longer reaches is forgotten."""
        with self.lock:
            before = self.held.get(folder, {})
        now = rooms_of(folder, before)
        with self.lock:
            self.held[folder] = now
        stamps = tuple(room.stamp for room in now.values())
        return Walked(files=files_of(now), stamps=stamps)


TREES = Trees()


def rooms_of(folder: Path, before: dict[str, Room]) -> dict[str, Room]:
    """Each folder of the task folder `folder` that the walk reaches, by its path in it, as
    `kept_room` gives it from the rooms `before`: no folder in one below the task's that
    holds `.git`."""
    now: dict[str, Room] = {}
    todo = [""]
    while todo:
        prefix = todo.pop()
        room = kept_room(folder / prefix if prefix else folder, before.get(prefix))
        now[prefix] = room
        if not (prefix and room.checkout):
            todo.extend(f"{prefix}{name}/" for name in room.rooms)
    return now


def files_of(rooms: dict[str, Room]) -> tuple[str, ...]:
    """The paths of the files of `rooms` in order: none of a folder below the task's that
    holds `.git`, and not the task's own record, lock and acts."""
    found = (
        f"{prefix}{name}"
        for prefix, room in rooms.items()
        if not (prefix and room.checkout)
        for name in room.files
    )
    return tuple(sorted(path for path in found if path not in OWN))


def kept_room(path: Path, kept: Room | None) -> Room:
    """The folder `path`: `kept` while its stamp is the one `kept` was listed at, else
    listed now."""
    stamp = stamped(path)
    if stamp is None:
        return Room(stamp=None)
    if kept is not None and kept.stamp == stamp:
        return kept
    return listed(path, stamp)


def listed(path: Path, stamp: Stamp) -> Room:
    """The folder `path` listed in one `os.scandir`, which tells a folder from a file with no
    `stat` but for a link: a link to a regular file is a file, and a link to a folder, a
    broken link or an entry that does not read is left out, as `folder.room` leaves it out. A
    folder that does not list is a room with no stamp, which the next walk lists again."""
    try:
        entries = list(os.scandir(path))
    except OSError:
        return Room(stamp=None)
    files: list[str] = []
    rooms: list[str] = []
    for entry in entries:
        with contextlib.suppress(OSError):
            if entry.is_dir(follow_symlinks=False):
                rooms.append(entry.name)
            elif entry.is_file():
                files.append(entry.name)
    names = {one.name for one in entries}
    return Room(
        stamp=stamp, files=tuple(files), rooms=tuple(rooms), checkout=CHECKOUT in names
    )
