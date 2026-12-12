"""The transcripts of every task of a workspace, kept in the process from one read to the next
by the stamps of the files they were read from, for the `Harness` port on Claude Code
(`harness_claude`).

The rule is the design's part 3: every task's `sessions.jsonl`, each transcript once, counted
for the task its first prompt names, else for the task of its line (`claude_transcript`). Each
read stamps every `sessions.jsonl` and every transcript their lines name (inode, size and
modification time) and reads again only what moved: the task folders when the stamp of their
folder `tasks/` moved, the lines of a `sessions.jsonl` whose stamp moved, and the first prompt
of a transcript whose stamp moved. The hook logs a transcript before
its first prompt is there, and a prompt that lands after a read moves the transcript's stamp, so
the next read finds the task it names, a fork logged under another task too. A file is stamped
before it is read: a write between the two moves the stamp again, and the next read reads it.
Nothing is kept for a time span, and a read with every stamp unchanged gives what a read of
every file would give.

One map a workspace, by its state folder, for the whole process: the board's server binds the
ports again at each step of a loop (`wiring.bound`), and every binding reads the same map, while
two workspaces never share one. A lock lets one read at a time through, since the server's loops
run in threads of their own. A command that runs once reads every file once.
"""

import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import claude_transcript
from lem.ports.harness import Transcript
from lem.store import guard, places, sessions
from lem.store.survey import FolderStamp, folder_stamp

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from lem.records.sessions import SessionLine

# A file's inode, size and modification time in nanoseconds; None for a file that is not there.
type Stamp = tuple[int, int, int] | None
type Lines = tuple[SessionLine, ...]
type ByTask = dict[str, tuple[Transcript, ...]]
# A task's `sessions.jsonl`, its stamp and its lines, by the task's name; a transcript, its stamp
# and the task its first prompt names, by its path as the lines give it. Each keeps its path, so
# that a read that stamps every file makes no path again.
type FileKept = tuple[Path, Stamp, Lines]
type NameKept = tuple[Path, Stamp, str | None]
# The names of the task folders with the stamp of their folder `tasks/`.
type Listing = tuple[FolderStamp, list[str]]


def stamp_of(path: Path) -> Stamp:
    """The stamp of the file at `path` now; None when it is not there or does not read."""
    try:
        found = path.stat()
    except OSError:
        return None
    return found.st_ino, found.st_size, found.st_mtime_ns


def task_names(state: Path, kept: Listing | None) -> Listing | None:
    """The name of every task folder of the state folder, in order, with the stamp of its
    folder `tasks/`: `kept` while that stamp stays, else listed again (an entry made, removed or
    renamed in it moves its modification time, a change of who may read it its change time,
    and a folder made again is a new inode); none when `tasks/` is no folder. The stamp is
    read before the list, so an entry made between the two moves it again. Refused for the
    state of the Lem before, which is read at every call."""
    folder = state / "tasks"
    stamp = folder_stamp(folder)
    if stamp is None:
        return None
    guard.readable(state)
    if kept is not None and kept[0] == stamp:
        return kept
    named = (path.name for path in folder.iterdir())
    return stamp, sorted(name for name in named if places.SLUG.fullmatch(name))


def file_now(state: Path, slug: str, before: Mapping[str, FileKept]) -> FileKept:
    """The lines of the task `slug`'s `sessions.jsonl`: as `before` keeps them while its stamp
    stays, else read again."""
    kept = before.get(slug)
    if kept is None:
        return file_read(state / "tasks" / slug / sessions.SESSIONS)
    path = kept[0]
    if stamp_of(path) == kept[1]:
        return kept
    return file_read(path)


def file_read(path: Path) -> FileKept:
    """The `sessions.jsonl` at `path` with its stamp, stamped before it is read."""
    stamp = stamp_of(path)
    return path, stamp, sessions.read(path.parent)


def name_now(transcript: str, kept: NameKept | None) -> NameKept:
    """The task the first prompt of the transcript at `transcript` names: `kept` while its
    stamp stays, else read again."""
    if kept is None:
        return name_read(Path(transcript))
    path = kept[0]
    if stamp_of(path) == kept[1]:
        return kept
    return name_read(path)


def name_read(path: Path) -> NameKept:
    """The transcript at `path`, its stamp and the task its first prompt names, stamped before
    it is read."""
    stamp = stamp_of(path)
    return path, stamp, claude_transcript.task_named(path)


def counted(lines: Lines, named: Mapping[str, NameKept]) -> ByTask:
    """The transcripts of each task by the rule, over `lines` by the time each started: each
    path once a task, with the session of its first line there."""
    found: dict[str, dict[str, Transcript]] = {}
    for line in lines:
        task = named[line.transcript][2] or line.task
        found.setdefault(task, {}).setdefault(
            line.transcript, Transcript(path=line.transcript, claude=line.claude)
        )
    return {task: tuple(paths.values()) for task, paths in found.items()}


@dataclass
class Kept:
    """One workspace's map: each `sessions.jsonl` with its stamp and lines, the names of the
    task folders with the stamp of `tasks/`, every line by the time it started, each transcript
    with its stamp and the task its first prompt names, and the transcripts of each task they
    give."""

    files: dict[str, FileKept] = field(default_factory=dict)
    listing: Listing | None = None
    lines: Lines = ()
    named: dict[str, NameKept] = field(default_factory=dict)
    by_task: ByTask = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def read(self, state: Path) -> ByTask:
        """The transcripts of each task of the workspace whose state folder is `state`, with
        every file whose stamp moved read again."""
        with self.lock:
            lines_moved = self.lines_read(state)
            names_moved = self.names_read()
            if lines_moved or names_moved:
                self.by_task = counted(self.lines, self.named)
            return dict(self.by_task)

    def lines_read(self, state: Path) -> bool:
        """Read again each `sessions.jsonl` whose stamp moved; whether any line moved."""
        before = self.files
        self.listing = task_names(state, self.listing)
        names = self.listing[1] if self.listing else []
        self.files = files_now(state, names, before)
        if stamps(before) == stamps(self.files):
            return False
        every = (line for kept in self.files.values() for line in kept[2])
        self.lines = tuple(sorted(every, key=lambda line: line.at))
        return True

    def names_read(self) -> bool:
        """Read again the first prompt of each transcript whose stamp moved; whether the task
        of any transcript moved, or a transcript came."""
        before = self.named
        paths = dict.fromkeys(line.transcript for line in self.lines)
        self.named = {path: name_now(path, before.get(path)) for path in paths}
        return any(
            path not in before or before[path][2] != kept[2]
            for path, kept in self.named.items()
        )


def files_now(
    state: Path, names: Iterable[str], before: Mapping[str, FileKept]
) -> dict[str, FileKept]:
    """The `sessions.jsonl` of each task folder `names` of the state folder, each kept from
    `before` while its stamp stays."""
    return {slug: file_now(state, slug, before) for slug in names}


def stamps(files: Mapping[str, FileKept]) -> list[tuple[str, Stamp]]:
    """Each task folder of `files`, in order, with its `sessions.jsonl`'s stamp."""
    return [(slug, kept[1]) for slug, kept in files.items()]


@dataclass
class Shelf:
    """Every workspace's map in this process, by its state folder, made at its first read."""

    kept: dict[Path, Kept] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def read(self, state: Path) -> ByTask:
        """The transcripts of each task of the workspace whose state folder is `state`."""
        with self.lock:
            kept = self.kept.setdefault(state, Kept())
        return kept.read(state)


SHELF = Shelf()


def by_task(state: Path) -> ByTask:
    """The transcripts that count for each task of the workspace whose state folder is
    `state`, from its map in this process. A task with no transcript is not in it."""
    return SHELF.read(state)
