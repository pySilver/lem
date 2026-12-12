"""Every task's record of a workspace for a comparison across its tasks, and the tasks whose
record does not read. A damaged record of another task leaves the comparison short and named,
never the command of this task stopped (`main:land.events_all` passed over a line that did not
read).

`Parsed` gives the same two reads, `records` and the refusal of `tasks.every`, to a reader that
reads them again and again, as each duty of the board server does at each tick: it keeps each
record with the stamp its file had, and parses again only a file whose stamp moved, whoever
wrote it. A record whose file does not read is read again at each read, so it reads as fresh
as a read of its own would.
"""

from dataclasses import dataclass, field
from functools import partial
from typing import TYPE_CHECKING, NamedTuple

from lem.kernel.errors import Fault, Refusal
from lem.store import task_file

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

# A file's inode, size and change time: a whole write (`files.write_whole`) moves the inode,
# and any other write moves the time.
type Stamp = tuple[int, int, int]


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
            unread.append(path.parent.name)
    return Survey(tuple(found), tuple(unread))


@dataclass
class Parsed:
    """Each record of one state folder as it was last parsed, by its path, with the stamp its
    file had just before that parse."""

    kept: dict[Path, tuple[Stamp, Record]] = field(default_factory=dict)

    def records(self, state: Path) -> Survey:
        """What `records` gives for `state`, each file whose stamp moved parsed again."""
        found: list[Record] = []
        unread: list[str] = []
        paths = self.listed(state)
        for path in paths:
            try:
                found.append(self.read(path))
            except Fault, OSError:
                unread.append(path.parent.name)
        return Survey(tuple(found), tuple(unread))

    def every(self, state: Path) -> tuple[Record, ...]:
        """What `tasks.every` gives for `state`, each file whose stamp moved parsed again: a
        record that does not read is read once more, and refused in the words of
        `task_file.required`."""
        return tuple(map(self.required, self.listed(state)))

    def listed(self, state: Path) -> list[Path]:
        """The record paths of `state`, with the kept records of every other path forgotten."""
        paths = task_file.paths(state)
        for gone in self.kept.keys() - set(paths):
            self.kept.pop(gone)
        return paths

    def required(self, path: Path) -> Record:
        """The record of `path`, or the refusal of a step that needs it."""
        try:
            return self.read(path)
        except Fault, OSError:
            return task_file.required(path)

    def read(self, path: Path) -> Record:
        """The record of `path`, kept while its file's stamp stays, else parsed again; what
        `task_file.read` raises when it does not read, and then nothing is kept of it."""
        stamp = stamped(path)
        kept = self.kept.pop(path, None)
        if kept is not None and kept[0] == stamp:
            self.kept[path] = kept
            return kept[1]
        record = task_file.read(path)
        if stamp is not None:
            self.kept[path] = (stamp, record)
        return record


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
