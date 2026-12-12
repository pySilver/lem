"""The machine's line of the runs that wait at the gate, in Lem's home folder: `load.line/` holds
one file for each run that waits, `PID.json`, locked by that run for its whole wait, and
`load.lock` is held by one look at a time, and by the free of a place (`land.line_join`,
`line_leave`, `line_live` and `line_wanted` on `main`).

An entry is live while a process holds its file's lock, however late its look comes; a lock that
a shared try takes is held by no process, so its run is gone (it ended, was stopped or killed,
or died in the middle of its write), and its file is removed. A run that is killed leaves the
line by the lock it loses.

The board server reads the line too, before it gives a queued task its turn (`waits`): a file
whose run is gone is no entry there either.
"""

import contextlib
import dataclasses
import fcntl
import time
from typing import IO, TYPE_CHECKING

import msgspec

from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.model.landing import checks_line

if TYPE_CHECKING:
    from pathlib import Path


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Patience:
    """How long a read of the line by another than a run waits for `load.lock`, and the pause
    between two tries, in seconds. The 5 seconds are an unmeasured estimate: several looks of
    the gate, a landing's each reading the records of a few repositories and a test run's none,
    and each holder holds the lock for one look or one free of a place."""

    bound: float = 5.0
    pause: float = 0.1


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Own:
    """This run's place in the line: its entry, its file, and the open file that holds it."""

    entry: checks_line.Entry
    path: Path
    stream: IO[str]


def joined(folder: Path, entry: checks_line.Entry, pid: int) -> Own:
    """The run's own entry, made under the hold of `load.lock`: its file `PID.json`, locked
    for the whole wait and written whole once."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{pid}.json"
    stream = path.open("a+", encoding="utf-8")
    try:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        stream.close()
        raise Refusal(
            "line",
            f"the line of the load gate holds {path} for a run that still waits, with this "
            f"process's id {pid}",
            "`lem land checks SLUG --status` of the task says which run waits",
        ) from None
    stream.seek(0)
    stream.truncate()
    stream.write(msgspec.json.encode(entry).decode())
    stream.flush()
    return Own(entry=entry, path=path, stream=stream)


def leave(own: Own) -> None:
    """The run leaves the line: its file goes, then its lock with the open file. A reader that
    opened the file before it went reads it as held, and one that opens it after finds none."""
    with contextlib.suppress(FileNotFoundError):
        own.path.unlink()
    own.stream.close()


def held(path: Path) -> checks_line.Entry | None:
    """The entry of `path` while a run holds it; None, and the file removed, when none does.
    The look takes the lock itself when no run holds it, as a shared try would."""
    try:
        stream = path.open("r", encoding="utf-8")
    except FileNotFoundError:
        return None
    with stream:
        if locks.taken(stream):
            with contextlib.suppress(FileNotFoundError):
                path.unlink()
            return None
        return entry_of(stream.read())


def entry_of(text: str) -> checks_line.Entry | None:
    """A held file's entry; a file that does not read is no run."""
    try:
        return msgspec.json.decode(text, type=checks_line.Entry)
    except msgspec.DecodeError:
        return None


def live(folder: Path, own: Own) -> checks_line.Line:
    """The runs that wait, this one last, under the hold of `load.lock`."""
    paths = sorted(folder.glob("*.json"))
    others = (held(path) for path in paths if path != own.path)
    return (*(entry for entry in others if entry is not None), own.entry)


def waits(folder: Path, lock: Path, patience: Patience) -> bool | None:
    """Whether a run waits in the line `folder`, of any repository and of either kind: a file
    whose lock a process holds, looked at under the hold of `lock`, which the read tries every
    `pause` seconds for `bound` seconds at most; None when another held it all that time.

    With no file in the line, or no folder, the line is empty, and the read takes no lock and
    makes no folder: the lock guards the look at a file, which takes the file's lock for a moment
    and refuses a run that joins then, and a run that joins just after a list with no file is
    the same as one that joins just after a read under the lock."""
    if not any(folder.glob("*.json")):
        return False
    deadline = time.monotonic() + patience.bound
    while True:
        with locks.tried(lock) as stream:
            if stream is not None:
                paths = sorted(folder.glob("*.json"))
                return any(held(path) is not None for path in paths)
        if time.monotonic() >= deadline:
            return None
        time.sleep(patience.pause)
