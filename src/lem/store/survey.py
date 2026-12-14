"""Every task's record of a workspace for a comparison across its tasks, and the tasks whose
record does not read. A damaged record of another task leaves the comparison short and named,
never the command of this task stopped (`main:land.events_all` passed over a line that did not
read).

`Parsed` gives the same two reads, `records` and the refusal of `tasks.every`, to a reader that
reads them again and again, as each duty of the board server does at each tick: it keeps each
record with the stamp its file had, and parses again only a file whose stamp moved, whoever
wrote it. A record whose file does not read is read again at each read, so it reads as fresh
as a read of its own would. It lists the folder `tasks/` again only when that folder's stamp
moved, and stamps each record's file at every read.

A task folder that went away between the list and the read (the prune's rename of an ended task
out of `tasks/`) is no task in either read, never one whose record does not read
(`task_file.present`).
"""

import stat
from dataclasses import dataclass, field
from functools import partial
from typing import TYPE_CHECKING, NamedTuple

from lem.kernel.errors import Fault, Refusal
from lem.store import guard, places, task_file

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

# A file's inode, size and modification time: a whole write (`files.write_whole`) moves the inode,
# and any other write moves the time.
type Stamp = tuple[int, int, int]
# A folder's inode, modification time and change time.
type FolderStamp = tuple[int, int, int]
# A record's path with its file's stamp, None when the file does not stamp.
type Stamped = tuple[Path, Stamp | None]
# The record paths of the folder `tasks/` with the folder's stamp they were listed at.
type Listing = tuple[FolderStamp, list[Path]]


class Survey(NamedTuple):
    """The records that read, by slug, and the folder names of those that do not."""

    readable: tuple[Record, ...]
    unread: tuple[str, ...]


def records(state: Path) -> Survey:
    """The record of every task in `state` that reads, by slug, and the slugs of those whose
    `task.json` is no record."""
    found: list[Record] = []
    unread: list[str] = []
    for path in task_file.paths(state):
        try:
            found.append(task_file.read(path))
        except Fault, OSError:
            unread.extend(damaged(path))
    return Survey(tuple(found), tuple(unread))


def damaged(path: Path) -> tuple[str, ...]:
    """The slug of the record path `path` that did not read, when its folder still holds a
    task; none when the folder went away after the list."""
    return (path.parent.name,) if task_file.published(path) else ()


@dataclass
class Parsed:
    """Each record of one state folder as it was last parsed, by its path, with the stamp its
    file had just before that parse."""

    kept: dict[Path, tuple[Stamp, Record]] = field(default_factory=dict)
    listing: Listing | None = None

    def records(self, state: Path) -> Survey:
        """What `records` gives for `state`, each file whose stamp moved parsed again."""
        found: list[Record] = []
        unread: list[str] = []
        for path, stamp in self.stamped(state):
            try:
                found.append(self.read(path, stamp))
            except Fault, OSError:
                unread.extend(damaged(path))
        return Survey(tuple(found), tuple(unread))

    def every(self, state: Path) -> tuple[Record, ...]:
        """What `tasks.every` gives for `state`, each file whose stamp moved parsed again: a
        record that does not read is read once more, and refused in the words of
        `task_file.required`, or left out when its folder went away after the list."""
        listed = self.stamped(state)
        found = (self.present(path, stamp) for path, stamp in listed)
        return tuple(filter(None, found))

    def stamped(self, state: Path) -> list[Stamped]:
        """The record path of each task folder of `state` that holds a task, as
        `task_file.paths` names them, each with its file's stamp, read before any parse of it;
        the kept records of every other path forgotten. A record file that stamps holds a task,
        so only a path whose file does not stamp asks `task_file.published` (a damaged or
        half-made folder)."""
        each = ((path, stamped(path)) for path in self.candidates(state))
        found = [pair for pair in each if holds(*pair)]
        named = {path for path, _ in found}
        for gone in self.kept.keys() - named:
            self.kept.pop(gone)
        return found

    def candidates(self, state: Path) -> list[Path]:
        """The record path of each task folder of `state` (`task_file.candidates`), listed again
        only when the stamp of its folder `tasks/` moved: an entry made, removed or renamed in
        it moves its modification time, a change of who may read it moves its change time, and
        a folder made again is a new inode. The stamp is read before the list, so an entry made
        between the two moves it again; the state folder's guard is read at every call."""
        guard.readable(state)
        stamp = folder_stamp(state / places.TASKS)
        listing = self.listing
        if stamp is not None and listing is not None and listing[0] == stamp:
            return listing[1]
        found = task_file.candidates(state)
        self.listing = None if stamp is None else (stamp, found)
        return found

    def present(self, path: Path, stamp: Stamp | None) -> Record | None:
        """The record of `path`, whose file had the stamp `stamp`; None when its folder went
        away after the list, else the refusal of a step that needs it."""
        try:
            return self.read(path, stamp)
        except Fault, OSError:
            return task_file.present(path)

    def read(self, path: Path, stamp: Stamp | None) -> Record:
        """The record of `path`, whose file had the stamp `stamp` just now, kept while that
        stamp stays, else parsed again; what `task_file.read` raises when it does not read, and
        then nothing is kept of it."""
        kept = self.kept.pop(path, None)
        if kept is not None and kept[0] == stamp:
            self.kept[path] = kept
            return kept[1]
        record = task_file.read(path)
        if stamp is not None:
            self.kept[path] = (stamp, record)
        return record


def holds(path: Path, stamp: Stamp | None) -> bool:
    """Whether the task folder of the record path `path`, whose file stamped as `stamp`, holds
    a task: a record file that stamps is there, so `task_file.published` is asked only of a
    file that does not stamp."""
    return stamp is not None or task_file.published(path)


def folder_stamp(folder: Path) -> FolderStamp | None:
    """A folder's inode, modification time and change time, through a link; None when it is
    no folder."""
    try:
        facts = folder.stat()
    except OSError:
        return None
    if not stat.S_ISDIR(facts.st_mode):
        return None
    return facts.st_ino, facts.st_mtime_ns, facts.st_ctime_ns


def stamped(path: Path) -> Stamp | None:
    """The stamp of the file `path`, through a link; None when it cannot be read."""
    try:
        facts = path.stat()
    except OSError:
        return None
    return facts.st_ino, facts.st_size, facts.st_mtime_ns


def warnings(state: Path, unread: tuple[str, ...]) -> tuple[str, ...]:
    """The lines a workspace view shows for its unread records, each with the way on: the
    task's own session repairs it, and one opens for a task with no session."""
    return tuple(map(partial(warning, state), unread))


def warning(state: Path, slug: str) -> str:
    """The line of one unread record."""
    path = state / "tasks" / slug / task_file.RECORD
    return (
        f"Lem omitted {path}: the record does not read. The task's own session repairs it; "
        f"for a task with no session, lem session open {slug} --why record opens one."
    )


def require_complete(warnings: tuple[str, ...]) -> None:
    """Refuse an action when it requires a complete survey."""
    if warnings:
        why = " ".join(warnings)
        raise Refusal(
            "unread-task-record",
            f"Lem needs every task record for this step. {why}",
            "The session of each task listed here repairs its record, as its line says.",
        )
