"""The fence of the test entry: while `LEM_TEST_ROOT` names the run's temporary root, a path
outside it is a fault, so that no test reaches the real state or home that the owner's board
server reads.

Every writer of a state folder or of Lem's home passes here with the path it writes, resolved, so
that a link under a test's own folder carries no write past it: `kernel.files`, `kernel.locks`,
the store's own opens, the folders' markers, and each reader of a workspace.

A trip can end where no case looks: a hook exits 0 whatever happens, a command that faults exits
3 to a case that may not read its code, and a loop of the board logs a fault and goes on. So each
trip first appends one line to `ROOT/reached`, the JSON of `Trip`: the path, the root, and the
case that pytest names in `PYTEST_CURRENT_TEST` in the process that tripped, which a case's
subprocesses inherit. The tests' `Setup` plugin takes the lines of each case after each of its
phases and fails that case with them; the entry fails the run on a line no case took. A hook
writes the same line on the standard library alone (`hooks.fence`). Each writer and reader holds
the file's lock, so a reader that takes its own lines out loses no other's.
"""

import fcntl
import os
from pathlib import Path

import msgspec

from lem.kernel.errors import Fault

# The variable the test entry sets to its temporary root.
TEST_ROOT = "LEM_TEST_ROOT"
# The file in the root that holds one line for each trip.
REACHED = "reached"
# What pytest names the running case and its phase by: `NODEID (call)`.
CASE = "PYTEST_CURRENT_TEST"


class Trip(msgspec.Struct, frozen=True, kw_only=True):
    """One trip of the fence: the path a test reached, resolved, the root it is outside, and
    the case and phase pytest named in the process that reached it (empty outside a case)."""

    path: str
    root: str
    case: str

    def said(self) -> str:
        """The trip in words, as the case that made it fails with them."""
        return f"a test reached {self.path}, outside its own folder {self.root}"

    def of(self, nodeid: str) -> bool:
        """Whether the case `nodeid` made the trip, in any of its phases."""
        named = self.case.rpartition(" (")[0]
        return named == nodeid


def inside_test_root(path: Path) -> None:
    """Fault when a test reaches `path` outside its own temporary root, and keep the trip in
    the root first."""
    root = os.environ.get(TEST_ROOT)
    if not root:
        return
    real = path.resolve()
    if real.is_relative_to(Path(root).resolve()):
        return
    case = os.environ.get(CASE, "")
    trip = Trip(path=str(real), root=root, case=case)
    with (Path(root) / REACHED).open("ab") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.write(line_of(trip))
    raise Fault(
        f"{trip.said()}: give it a repository and a home of its own (tests/fakes/repo.py, "
        "the entry's HOME)"
    )


def line_of(trip: Trip) -> bytes:
    """The line of `trip` in the root's file."""
    return b"".join((msgspec.json.encode(trip), b"\n"))


def trips_of(body: bytes) -> list[Trip]:
    """The trips that the lines `body` hold."""
    return [msgspec.json.decode(line, type=Trip) for line in body.splitlines() if line]


def taken(root: Path, nodeid: str) -> tuple[Trip, ...]:
    """Take the trips of the case `nodeid` out of the root's file, and give them; the trips of
    other cases stay."""
    reached = root / REACHED
    if not reached.is_file():
        return ()
    with reached.open("r+b") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        trips = trips_of(stream.read())
        mine = tuple(trip for trip in trips if trip.of(nodeid))
        if mine:
            stream.seek(0)
            stream.truncate()
            kept = (trip for trip in trips if not trip.of(nodeid))
            stream.writelines(map(line_of, kept))
    return mine


def left(root: Path) -> list[Trip]:
    """The trips no case took, read once every case has ended."""
    reached = root / REACHED
    return trips_of(reached.read_bytes()) if reached.is_file() else []
