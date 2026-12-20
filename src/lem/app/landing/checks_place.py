"""The places of the counted test runs of this machine, in two counts of `load.slots` of
`machine.toml` each (`checks_gate.py` admits them): the landings' places, for a landing's
checks, a sync's checks and the polish pass's check of the criteria when they name a test, and
the test runs' places, for `lem fence` and `lem serial`. A test run never waits for a landing's
place, nor a landing for a test run's. Hold a numbered place by file lock until the run ends.
Pass no place descriptor to the command: a server left behind must not keep it. The prior
release sees only `places/*.lock`, not `places/test/`.

Count again under `load.lock` at the take since a lend can end after the look. An ancestor
holding either kind covers nested calls. Record takes, frees, lends and returns in
`places.log`.
"""

import dataclasses
import os
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Self

import msgspec
import psutil

from lem.app.landing import checks_lent, checks_outside
from lem.kernel import fence, locks
from lem.kernel.errors import Fault
from lem.model.landing import checks_line
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from io import TextIOWrapper

FOLDER = "places"
# The folder of the test runs' places, inside FOLDER.
TESTS = "test"
LOG = "places.log"
LOCK = ".lock"
# The highest process id that is never a holder: the kernel's and launchd's, above every process.
SYSTEM = 1


class Logged(Frozen, frozen=True, kw_only=True):
    """One line of `places.log`: its moment, a take or a free, the place, the places of its kind
    held after it and the count of its kind in force, the kind of run, its task, its repository,
    its process (the place's holder), at a take the test runs of the repository that hold no
    place (-1 for a denied count), and whether it is a lend or a return (`checks_lend.py`)."""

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
    lend: Literal["lend", "return"] | None = None


@dataclasses.dataclass(kw_only=True, slots=True)
class Held:
    """A place this process holds: its line in the log, and the open lock file."""

    line: Logged
    stream: TextIOWrapper

    def named(self, home: Path, folder: Path, number: int) -> Self:
        """Write this process's id into the place `number` taken in `folder`, then the log's
        line: the places of its kind held with this one, and the test runs that hold no place of
        either count, this one's among the holders."""
        self.stream.seek(0)
        self.stream.truncate()
        self.stream.write(str(os.getpid()))
        self.stream.flush()
        held = checks_lent.counted(folder, self.line.places).held
        every = holders(home / FOLDER, home / FOLDER / TESTS)
        outside = checks_outside.counted(Path(self.line.repo), every)
        self.line = msgspec.structs.replace(
            self.line, place=number, held=held, outside=outside
        )
        self.logged(home, self.line)
        return self

    def freed(self, home: Path, at: Moment, places: int) -> None:
        """Give the place back, then the log's line, with the count in force now and the places
        of its kind held after it."""
        self.stream.close()
        test = self.line.kind == "test"
        held = checks_lent.counted(folder_of(home, test=test), places).held
        free = msgspec.structs.replace(self.line, at=at, act="free", places=places)
        self.logged(home, msgspec.structs.replace(free, held=held, outside=0))

    def logged(self, home: Path, line: Logged) -> None:
        """Append one line to `places.log`, under the hold of `load.lock`."""
        path = home / LOG
        fence.inside_test_root(path)
        with path.open("ab") as stream:
            stream.write(b"".join((msgspec.json.encode(line), b"\n")))


def folder_of(home: Path, *, test: bool) -> Path:
    """The folder of the places of one kind: the test runs', or the landings'."""
    landings = home / FOLDER
    return landings / TESTS if test else landings


def holders(*folders: Path) -> tuple[int, ...]:
    """The process of each held place file of the `folders`, 0 for one whose file names none;
    under the hold of `load.lock`, since the look takes a free file's lock for a moment."""
    found: list[int] = []
    paths = (path for folder in folders for path in folder.glob(f"*{LOCK}"))
    for path in sorted(paths):
        with locks.tried(path) as stream:
            if stream is None:
                text = path.read_text(encoding="utf-8").strip()
                found.append(int(text) if text.isdigit() else 0)
    return tuple(found)


def held_of(home: Path, places: int, *, test: bool) -> int:
    """How many places of one kind (`test`, the test runs'; else the landings') are held or
    reserved for returns (`checks_lent.counted`) when the machine counts `places`, under the
    hold of `load.lock`."""
    return checks_lent.counted(folder_of(home, test=test), places).held


def room(home: Path, places: int, *, test: bool) -> checks_line.Room | None:
    """The places of one kind and how many are held (`held_of`), under the hold of
    `load.lock`; None when the machine counts none."""
    if not places:
        return None
    return checks_line.Room(places=places, held=held_of(home, places, test=test))


def lent_of(folder: Path, places: int) -> int | None:
    """The live lends of the places of `folder`, counted again under the hold of `load.lock`;
    None when the count admits no run, every one of its `places` held or reserved."""
    count = checks_lent.counted(folder, places)
    return None if count.held >= places else len(count.lends)


def taken(home: Path, places: int, line: Logged) -> Held | None:
    """Take the first free file of `1 ... places + live lends` of the run's kind, under the
    hold of `load.lock`, and write its holder (`Held.named`); None when the machine counts none,
    or when the count, read again, admits no run: a lend ended since the look, with the process
    that held it. A count that admits a run and a take that finds no free file is a fault: every
    take holds that lock."""
    if not places:
        return None
    folder = folder_of(home, test=line.kind == "test")
    folder.mkdir(parents=True, exist_ok=True)
    lent = lent_of(folder, places)
    if lent is None:
        return None
    for number in range(1, places + lent + 1):
        path = folder / f"{number}{LOCK}"
        fence.inside_test_root(path)
        stream = path.open("a+", encoding="utf-8")
        if locks.taken(stream):
            return Held(line=line, stream=stream).named(home, folder, number)
        stream.close()
    raise Fault(f"no place of {folder} was free, though the look found one free")


def ancestors() -> tuple[psutil.Process, ...]:
    """The parents of this run, nearest first. A worker can read its own parent chain
    where `Process.parents()` fails on the list of every process. Stop at a lost or
    reused id, as `Process.parent()` does."""
    chain: list[psutil.Process] = []
    child = psutil.Process()
    try:
        while child.pid > SYSTEM:
            pid = child.ppid()
            if pid <= SYSTEM:
                break
            parent = psutil.Process(pid)
            if parent.create_time() > child.create_time():
                break
            chain.append(parent)
            child = parent
    except psutil.NoSuchProcess:
        return tuple(chain)
    return tuple(chain)


def inside(home: Path, lock: Path) -> bool:
    """Whether a process above this one holds a place of either count of this home, read under
    the hold of `lock`."""
    if not (home / FOLDER).is_dir():
        return False
    with locks.held(lock):
        held = set(holders(home / FOLDER, home / FOLDER / TESTS))
    if not held:
        return False
    return any(process.pid in held for process in ancestors())
