"""The places of the heavy test runs of this machine: `load.slots` of `machine.toml` says how many
go at one time (`checks_gate.py` admits them).

A place is a file `places/N.lock` of Lem's home folder, held with `flock` by the run that took
it, for the run's whole life: a landing's checks from their first command to the end of the
check of the criteria, and the command of `lem fence` or `lem serial`. The run makes the file's
descriptor inheritable and names it, with its own process and the file, in `LEM_PLACE`
(`kernel/procs.py`), and every command it starts gets it, so the place stays held while a
process of the run that has it still runs, and the system frees it when the last one ends,
however the run ends, a kill too. No daemon and no database: a dead run's lock is gone with it.

A command inside a run that holds a place (a landing's `lem serial`, `lem fence -- lem serial`,
`lem serial -- lem fence`) has its descriptor or its process above it, and takes no second place
(`inside`). Each take and each free is one line of `places.log` in Lem's home folder, with the
moment, the run and the places held after it, so that a trial reads that the holders never
passed the places; a run that is killed writes no free, and the next line counts the places held
at its moment.
"""

import dataclasses
import os
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Self

import msgspec
import psutil

from lem.kernel import fence, locks, procs
from lem.kernel.errors import Fault
from lem.model.landing import checks_line
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from collections.abc import Mapping
    from io import TextIOWrapper

FOLDER = "places"
LOG = "places.log"
LOCK = ".lock"
# A place's descriptor goes to every command of its run.
INHERITED = True


class Logged(Frozen, frozen=True, kw_only=True):
    """One line of `places.log`: its moment, a take or a free, the place, the places held after
    it and the machine's count, the kind of run, its task, its repository and its process."""

    at: Moment
    act: Literal["take", "free"]
    place: int
    held: int
    places: int
    kind: Literal["landing", "test"]
    task: str
    repo: str
    pid: int


@dataclasses.dataclass(kw_only=True, slots=True)
class Held:
    """A place this process holds: its line in the log, the open lock file, and what
    `LEM_PLACE` said before the run named it."""

    line: Logged
    stream: TextIOWrapper
    before: str | None = None

    def named(self, home: Path, number: int) -> Self:
        """Name the place taken for the commands of the run: its descriptor inheritable, and
        `LEM_PLACE`; then the log's line, with the places held."""
        descriptor = self.stream.fileno()
        os.set_inheritable(descriptor, INHERITED)
        self.before = os.environ.get(procs.PLACE)
        holder, path = os.getpid(), self.stream.name
        os.environ[procs.PLACE] = f"{descriptor}:{holder}:{path}"
        room_now = room(home / FOLDER, self.line.places)
        self.line = msgspec.structs.replace(self.line, place=number, held=room_now.held)
        logged(home, self.line)
        return self

    def freed(self, home: Path, at: Moment) -> None:
        """Give the place back: `LEM_PLACE` as it was, and the lock file closed, so the place is
        free once no command of the run holds its descriptor; then the log's line."""
        if self.before is None:
            os.environ.pop(procs.PLACE, None)
        else:
            os.environ[procs.PLACE] = self.before
        self.stream.close()
        held = room(home / FOLDER, self.line.places).held
        free = msgspec.structs.replace(self.line, at=at, act="free")
        logged(home, msgspec.structs.replace(free, held=held))


def busy(path: Path) -> bool:
    """Whether a process holds the place of `path`."""
    with locks.tried(path) as stream:
        return stream is None


def room(folder: Path, places: int) -> checks_line.Room:
    """The machine's places and how many of every place file are held now, under the hold of
    `load.lock`, so that no take comes between."""
    folder.mkdir(parents=True, exist_ok=True)
    held = sum(map(busy, folder.glob(f"*{LOCK}")))
    return checks_line.Room(places=places, held=held)


def taken(home: Path, places: int, line: Logged) -> Held:
    """Take the first free place of the `places`, under the hold of `load.lock`, and name it
    for the commands of the run (`Held.named`). A look that found one free and a take that
    finds none is a fault: every take holds that lock."""
    folder = home / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    for number in range(1, places + 1):
        path = folder / f"{number}{LOCK}"
        fence.inside_test_root(path)
        stream = path.open("a+", encoding="utf-8")
        if locks.taken(stream):
            return Held(line=line, stream=stream).named(home, number)
        stream.close()
    raise Fault(f"no place of {folder} was free, though the look found one free")


def inside(home: Path, environ: Mapping[str, str]) -> bool:
    """Whether this process runs inside a run that holds a place of this home: it has the
    place's descriptor, or the run's process is above it."""
    _, _, rest = environ.get(procs.PLACE, "").partition(":")
    holder, _, path = rest.partition(":")
    if not path or Path(path).parent != home / FOLDER:
        return False
    if procs.passed(environ):
        return True
    above = (process.pid for process in psutil.Process().parents())
    return holder.isdigit() and int(holder) in set(above)


def logged(home: Path, line: Logged) -> None:
    """Append one line to `places.log`, under the hold of `load.lock`."""
    path = home / LOG
    fence.inside_test_root(path)
    with path.open("ab") as stream:
        stream.write(b"".join((msgspec.json.encode(line), b"\n")))
