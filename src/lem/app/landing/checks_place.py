"""The places of the counted test runs of this machine: `load.slots` of `machine.toml` says how
many go at one time (`checks_gate.py` admits them). The count covers a landing's checks, the
polish pass's check of the criteria, a sync's checks, `lem fence` and `lem serial`.

A place is a file `places/N.lock` of Lem's home folder, held with `flock` by the one `lem`
process that took it, which writes its process id into the file. That process waits for its
command and ends the command's process group, as Lem ends a check's group, before it gives the
place back; the system frees the place when that process ends, however it ends. No descriptor
goes to the commands, so a server a test leaves running holds no place. A process the run
started and a kill left behind runs on with the place free: the smaller failure of the two.

A call is inside a run that holds a place when one of the processes above it holds one
(`inside`): a landing's `lem serial`, a fence's `lem serial`, a worker two levels down. It
takes no second place. Each take and each free is one line of `places.log` in Lem's home folder,
with the moment, the run, the places held after it and the count in force, and at a take the
test runs of the repository that hold no place (`checks_outside.py`), so that a trial reads that
the holders never passed the places and how often a test run went past the count; a run that
is killed writes no free, and the next line counts the places held at its moment.
"""

import dataclasses
import os
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Self

import msgspec
import psutil

from lem.app.landing import checks_outside
from lem.kernel import fence, locks
from lem.kernel.errors import Fault
from lem.model.landing import checks_line
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from io import TextIOWrapper

FOLDER = "places"
LOG = "places.log"
LOCK = ".lock"
# The highest process id that is never a holder: the kernel's and launchd's, above every process.
SYSTEM = 1


class Logged(Frozen, frozen=True, kw_only=True):
    """One line of `places.log`: its moment, a take or a free, the place, the places held after
    it and the machine's count in force, the kind of run, its task, its repository, its process,
    and at a take the test runs of the repository that hold no place."""

    at: Moment
    act: Literal["take", "free"]
    place: int
    held: int
    places: int
    kind: Literal["landing", "test"]
    task: str
    repo: str
    pid: int
    outside: int = 0


@dataclasses.dataclass(kw_only=True, slots=True)
class Held:
    """A place this process holds: its line in the log, and the open lock file."""

    line: Logged
    stream: TextIOWrapper

    def named(self, home: Path, number: int, before: tuple[int, ...]) -> Self:
        """Write this process's id into the place taken, then the log's line: the places held
        with this one, and the test runs that hold no place."""
        self.stream.seek(0)
        self.stream.truncate()
        self.stream.write(str(os.getpid()))
        self.stream.flush()
        mine = (*before, os.getpid())
        outside = checks_outside.counted(Path(self.line.repo), mine)
        self.line = msgspec.structs.replace(
            self.line, place=number, held=len(mine), outside=outside
        )
        logged(home, self.line)
        return self

    def freed(self, home: Path, at: Moment, places: int) -> None:
        """Give the place back, then the log's line, with the count in force now."""
        self.stream.close()
        held = len(holders(home / FOLDER))
        free = msgspec.structs.replace(self.line, at=at, act="free", places=places)
        logged(home, msgspec.structs.replace(free, held=held, outside=0))


def holders(folder: Path) -> tuple[int, ...]:
    """The process of each held place file, 0 for one whose file names none; under the hold of
    `load.lock`, since the look takes a free file's lock for a moment."""
    if not folder.is_dir():
        return ()
    found: list[int] = []
    for path in sorted(folder.glob(f"*{LOCK}")):
        with locks.tried(path) as stream:
            if stream is None:
                text = path.read_text(encoding="utf-8").strip()
                found.append(int(text) if text.isdigit() else 0)
    return tuple(found)


def room(home: Path, places: int) -> checks_line.Room | None:
    """The machine's places and how many are held now, under the hold of `load.lock`; None
    when it counts none."""
    if not places:
        return None
    return checks_line.Room(places=places, held=len(holders(home / FOLDER)))


def taken(home: Path, places: int, line: Logged) -> Held | None:
    """Take the first free place of the `places`, under the hold of `load.lock`, and write its
    holder (`Held.named`); None when the machine counts none. A look that found one free and a
    take that finds none is a fault: every take holds that lock."""
    if not places:
        return None
    folder = home / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    before = holders(folder)
    for number in range(1, places + 1):
        path = folder / f"{number}{LOCK}"
        fence.inside_test_root(path)
        stream = path.open("a+", encoding="utf-8")
        if locks.taken(stream):
            return Held(line=line, stream=stream).named(home, number, before)
        stream.close()
    raise Fault(f"no place of {folder} was free, though the look found one free")


def inside(home: Path, lock: Path) -> bool:
    """Whether a process above this one holds a place of this home, read under the hold of
    `lock`."""
    if not (home / FOLDER).is_dir():
        return False
    with locks.held(lock):
        held = set(holders(home / FOLDER))
    above = {process.pid for process in psutil.Process().parents()}
    return any(pid > SYSTEM for pid in held & above)


def logged(home: Path, line: Logged) -> None:
    """Append one line to `places.log`, under the hold of `load.lock`."""
    path = home / LOG
    fence.inside_test_root(path)
    with path.open("ab") as stream:
        stream.write(b"".join((msgspec.json.encode(line), b"\n")))
