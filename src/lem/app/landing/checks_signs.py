"""The signs that a place of one kind of run can have freed, or that a run's turn can have come,
which a run that waits at the gate reads in the pause between two looks (`checks_gate.py`), so
that it looks again at once rather than at the end of the pause.

A run notes the signs of its kind under the same hold of `load.lock` as its look, before the
look reads the line and the places, so that a free during the look or between the look and the
pause is not missed (`noted`); then, after each step of the pause, it reads whether one changed
since (`Signs.changed`). A sign of a kind (the test runs', or the landings') is one of these:

- a new line of `places.log` of that kind (a take, a free, a lend or its return), or a log that
  got shorter;
- a place file of that kind, or a lend file of its places, whose process, as the file names it,
  no longer runs: a holder that a `kill -9` ended writes no line, and a run of the release
  before ends by the same read;
- a run of that kind in the line (`load.line/PID.json`) that was there at the note and left
  it, or whose process no longer runs.

A run that joins the line is no sign. The signs are read with no lock at all, neither
`load.lock` nor a try of the `flock` of a place, a lend or a line file: a try by a waiting run
makes the file read as held to a look of either release at that moment, and with one place
the take of that look then finds no free file and faults (`checks_place.taken`). They are plain
reads of files and of processes. A line of the log is read once it is whole, at the next step.
A file in the middle of its write (an empty place file, a line file that does not decode) is read
as it is: a sign it hides is missed, and the run looks again at the end of its pause, as it would
with no signs; the look decides every start, and a sign only ends the pause early.
"""

import contextlib
import dataclasses
import os
from typing import TYPE_CHECKING

import msgspec
import psutil

from lem.app.landing import checks_lent, checks_place
from lem.model.landing import checks_line
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

# The suffix of a run's file in the line.
JSON = ".json"


class Kind(Frozen, frozen=True, kw_only=True):
    """The kind of run that one line of `places.log` names; the rest of the line is read past."""

    kind: str


def ended(process: psutil.Process) -> bool:
    """Whether `process` no longer runs: gone, its id taken by a new process, or a zombie. A
    process this user may not read runs, as far as the run can tell."""
    try:
        return not process.is_running() or process.status() == psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return True
    except psutil.Error:
        return False


def running(pid: int) -> psutil.Process | None:
    """The process `pid` while it runs; None for an id of the system's, or a process gone."""
    if pid <= checks_place.SYSTEM:
        return None
    try:
        process = psutil.Process(pid)
    except psutil.Error:
        return None
    return None if ended(process) else process


def number_of(text: str) -> int:
    """The process id a place file names, 0 for a file that names none (empty, or in the middle
    of its write)."""
    stripped = text.strip()
    return int(stripped) if stripped.isdigit() else 0


def text_of(path: Path) -> bytes | None:
    """The bytes of `path`, with no lock; None when it is gone."""
    try:
        return path.read_bytes()
    except FileNotFoundError, IsADirectoryError:
        return None


def named(folder: Path) -> Iterator[int]:
    """The process each place file of `folder` names, and each lend file of its places: the
    held ones and the free ones alike, since a read with no lock cannot tell them apart."""
    for path in sorted(folder.glob(f"*{checks_place.LOCK}")):
        text = text_of(path)
        if text is not None:
            yield number_of(text.decode(errors="replace"))
    for path in sorted((folder / checks_lent.FOLDER).glob(f"*{checks_lent.LOCK}")):
        text = text_of(path)
        with contextlib.suppress(msgspec.DecodeError):
            yield msgspec.json.decode(text or b"", type=checks_lent.Lent).pid


def kind_in(path: Path) -> bool | None:
    """Whether the run of the line file `path` is a test run; None for a file that does not
    read: gone, or in the middle of its write."""
    try:
        return msgspec.json.decode(text_of(path) or b"", type=checks_line.Entry).test
    except msgspec.DecodeError:
        return None


def waiting(folder: Path, *, test: bool) -> Iterator[tuple[Path, psutil.Process]]:
    """Each file of the line `folder` of a run of the kind `test` whose process runs, with that
    process, but this process's own."""
    for path in sorted(folder.glob(f"*{JSON}")):
        process = run_of(path, test=test)
        if process is not None:
            yield path, process


def run_of(path: Path, *, test: bool) -> psutil.Process | None:
    """The process of the line file `path` while it runs, when its run is of the kind `test`
    and not this process; else None."""
    pid = int(path.stem) if path.stem.isdigit() else os.getpid()
    if pid == os.getpid() or kind_in(path) != test:
        return None
    return running(pid)


def kind_of(line: bytes) -> str | None:
    """The kind of run a line of `places.log` names; None for a line that does not read."""
    try:
        return msgspec.json.decode(line, type=Kind).kind
    except msgspec.DecodeError:
        return None


def left(path: Path, process: psutil.Process) -> bool:
    """Whether the run of the line file `path`, whose process is `process`, left the line or
    no longer runs."""
    return not path.exists() or ended(process)


def size_of(path: Path) -> int:
    """The size of `path` in bytes, 0 when it is not there."""
    try:
        return path.stat().st_size
    except FileNotFoundError:
        return 0


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Signs:
    """The signs of one kind of run at a note: `places.log` and its size, the processes of the
    places and lends of that kind that ran, and the runs of that kind in the line with their
    processes."""

    log: Path
    size: int
    kind: str
    holders: tuple[psutil.Process, ...]
    line: tuple[tuple[Path, psutil.Process], ...]

    def changed(self) -> bool:
        """Whether a sign changed since the note: a place of the kind can have freed, or a run
        before this one can have left the line."""
        if any(map(ended, self.holders)):
            return True
        if any(left(path, process) for path, process in self.line):
            return True
        return self.logged()

    def logged(self) -> bool:
        """Whether `places.log` has a whole new line of the kind since the note, or got
        shorter."""
        size = size_of(self.log)
        if size == self.size:
            return False
        if size < self.size:
            return True
        with self.log.open("rb") as stream:
            stream.seek(self.size)
            added = stream.read(size - self.size)
        lines = added.rpartition(b"\n")[0].splitlines()
        return self.kind in map(kind_of, lines)


def holders(home: Path, *, test: bool) -> tuple[psutil.Process, ...]:
    """The processes that run of the places of the kind `test` and of their lends."""
    found = map(running, named(checks_place.folder_of(home, test=test)))
    return tuple(process for process in found if process is not None)


def noted(home: Path, line: Path, *, test: bool) -> Signs:
    """The signs of the kind `test` (the test runs', or the landings') now, of the home `home`
    and its line `line`, before a look reads the line and the places under the hold of
    `load.lock`; read with no lock of their own."""
    log = home / checks_place.LOG
    return Signs(
        log=log,
        size=size_of(log),
        kind="test" if test else "landing",
        holders=holders(home, test=test),
        line=tuple(waiting(line, test=test)),
    )
