"""The Claude Code process of a transcript and the commands it runs, for the `Harness` port on
Claude Code (`harness_claude`).

A transcript is `FOLDER/projects/NAME/ID.jsonl`. The process of a Claude Code session is
`FOLDER/sessions/PID.json`, with `pid` and `sessionId`, in the folder that holds the transcript,
never one found from this process's own `CLAUDE_CONFIG_DIR`. Its children in the process table
are what it runs now: a command of the Bash tool, a background one and a subagent's too, a
hook's process, `caffeinate` (read on the owner's Mac with Claude Code 2.1.330, 2026-11-22:
`signs.py` on `main`). The process table is psutil's, behind `Table`, so that a test gives its
own.

On macOS the children of a process are the kernel's list of the processes whose parent it is
(`proc_listchildpids` of the system's libproc), one call; psutil's `children` reads the parent
of every process on the machine to find them, which took 35 ms of CPU for each call with 1,175
processes on the owner's Mac (2026-12-12, task lighter-board-server), and a list of 36 sessions
makes 36 calls. Elsewhere psutil's `children` stays.

A process file is read again only when its stamp moved (inode, size, modification time): a list of
36 sessions reads the process files of the folder once for each of its transcripts, and a
file that did not change gives the pid and the session it gave. The folder is listed again only
when its own stamp moved, as a file made, removed or renamed in it moves it; each file is
stamped at each read. A file or a folder that does not read is kept by nothing, so the next read
reads it again: a process file does not change while its session lives, and one failed open kept
under its stamp would hide the session's pid for the session's life. The table is read at each
read.
"""

import contextlib
import ctypes
import sys
import threading
from ctypes.util import find_library
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Protocol, Self

import msgspec
import psutil

from lem.store.survey import Stamp, stamped

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

# How many child pids the first buffer of a list holds; a list that fills it is read again with
# a larger one.
FIRST = 64
# The pattern of a process file's name.
PROCESS_FILE = "*.json"
# The process files of a folder, in order, with the folder's stamp they were listed at.
type Listed = tuple[Stamp | None, tuple[Path, ...]]


class Table(Protocol):
    """The machine's process table, read for one process at a time."""

    def children(self, pid: int) -> tuple[str, ...] | None:
        """The command lines of the direct children of the process `pid`; None when it is
        gone or the table does not read."""
        ...


class Machine:
    """The process table of this machine, through psutil, with the kernel's list of a
    process's children on macOS."""

    def children(self, pid: int) -> tuple[str, ...] | None:
        """The command lines of the direct children of the process `pid`; None when it is
        gone or the table does not read."""
        try:
            found = kids(psutil.Process(pid))
        except psutil.Error, OSError:
            return None
        return tuple(command_line(child) for child in found)


def kids(process: psutil.Process) -> list[psutil.Process]:
    """The direct children of `process` that still live when they are read."""
    if LISTER is None:
        return process.children()
    found: list[psutil.Process] = []
    for pid in child_pids(LISTER, process.pid):
        with contextlib.suppress(psutil.Error):
            found.append(psutil.Process(pid))
    return found


type Lister = Callable[[int, ctypes.Array[ctypes.c_int], int], int]


def lister() -> Lister | None:
    """The system's `proc_listchildpids` on macOS; None on another system."""
    name = find_library("proc") if sys.platform == "darwin" else None
    if name is None:
        return None
    listed = ctypes.CDLL(name, use_errno=True).proc_listchildpids
    listed.argtypes = (ctypes.c_int, ctypes.c_void_p, ctypes.c_int)
    listed.restype = ctypes.c_int
    return listed


def child_pids(listed: Lister, pid: int) -> tuple[int, ...]:
    """The pids of the processes whose parent is `pid`, in one call of the kernel's list;
    `OSError` when the list does not read."""
    size = FIRST
    while True:
        buffer = (ctypes.c_int * size)()
        count = listed(pid, buffer, ctypes.sizeof(buffer))
        if count < 0:
            raise OSError(ctypes.get_errno(), "proc_listchildpids did not read")
        if count < size:
            return tuple(buffer[:count])
        size *= 4


LISTER = lister()


class ProcessFile(msgspec.Struct, frozen=True, kw_only=True):
    """A Claude Code process file: the pid and the session it runs."""

    pid: int
    session: str = msgspec.field(name="sessionId")

    @classmethod
    def read(cls, path: Path) -> Self | None:
        """The process file at `path`; None when its bytes are no process file, and `OSError`
        when it does not read."""
        try:
            return msgspec.json.decode(path.read_bytes(), type=cls)
        except msgspec.DecodeError:
            return None


def command_line(process: psutil.Process) -> str:
    """The command line of a process, its words joined by spaces; empty when it has gone or
    does not read."""
    try:
        words = process.cmdline()
    except psutil.Error, OSError:
        return ""
    return " ".join(words)


def folder_of(transcript: Path) -> Path | None:
    """The Claude Code folder of a transcript `FOLDER/projects/NAME/ID.jsonl`, or None for a
    path that is not in that form."""
    parents = transcript.parents
    if not parents[2:] or parents[1].name != "projects":
        return None
    return parents[2]


def pids_of(transcript: Path, claude: str) -> frozenset[int]:
    """The pids that the process files of the transcript's folder give the session `claude`;
    a file that does not read names none."""
    folder = folder_of(transcript)
    found = FILES.read(folder / "sessions") if folder else ()
    return frozenset(each.pid for each in found if each and each.session == claude)


@dataclass
class Files:
    """Each process file as it was last read, by its path, with the stamp it had before that
    read, and the process files of each folder, with the folder's stamp they were listed at,
    for every thread of the process."""

    held: dict[Path, tuple[Stamp, ProcessFile | None]] = field(default_factory=dict)
    listed: dict[Path, Listed] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def read(self, folder: Path) -> tuple[ProcessFile | None, ...]:
        """The process files of `folder`, each read again when its stamp moved."""
        return tuple(map(self.one, self.paths(folder)))

    def paths(self, folder: Path) -> tuple[Path, ...]:
        """The process files of `folder`, in order, listed again when the folder's stamp
        moved (a file made, removed or renamed in it moves it); the files kept of it that are
        gone are forgotten then. The stamp is read before the list, so a file made between the
        two moves it again. A folder that does not list gives none, and is kept by nothing."""
        stamp = stamped(folder)
        with self.lock:
            kept = self.listed.get(folder)
        if kept is not None and kept[0] == stamp:
            return kept[1]
        try:
            paths = () if stamp is None else listed_in(folder)
        except OSError:
            return ()
        with self.lock:
            self.listed[folder] = (stamp, paths)
            self.forget(folder, set(paths))
        return paths

    def forget(self, folder: Path, named: set[Path]) -> None:
        """Forget the files kept of `folder` that are not among `named`; the caller holds
        the lock."""
        gone = [
            path for path in self.held if path.parent == folder and path not in named
        ]
        for path in gone:
            self.held.pop(path)

    def one(self, path: Path) -> ProcessFile | None:
        """The process file at `path`, kept while its stamp stays; None when it does not read,
        and then kept by nothing."""
        stamp = stamped(path)
        with self.lock:
            kept = self.held.get(path)
        if stamp is not None and kept is not None and kept[0] == stamp:
            return kept[1]
        try:
            read = ProcessFile.read(path)
        except OSError:
            stamp, read = None, None
        with self.lock:
            self.held.pop(path, None)
            if stamp is not None:
                self.held[path] = (stamp, read)
        return read


FILES = Files()


def listed_in(folder: Path) -> tuple[Path, ...]:
    """The process files of `folder`, in order; `OSError` when it does not list, where a glob
    would give none."""
    entries = tuple(folder.iterdir())
    return tuple(sorted(path for path in entries if path.match(PROCESS_FILE)))


def children(table: Table, pids: frozenset[int]) -> tuple[str, ...] | None:
    """The command lines of the direct children of those of `pids` that live; None when none
    lives or the table does not read: with no process there is no evidence that no shell
    runs."""
    found = (table.children(pid) for pid in sorted(pids))
    alive = [each for each in found if each is not None]
    if not alive:
        return None
    return tuple(command for each in alive for command in each)
