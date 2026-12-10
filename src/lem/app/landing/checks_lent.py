"""The places lent by the runs that wait for the repository's serial lock (`checks_lend.py`), as
the count of places reads them (`checks_place.room` and `taken`), under the hold of `load.lock`.

A run that waits for the serial lock while nothing else of its run goes on lends the place of
its run: it holds the file `lent/N.lock` in the folder of that place's count with `flock` for its
wait, and writes into it a `Lent`. A lend is live while its file is held and the place's holder
still holds place N, as the place's file names it: after a kill of the holder, its place's file
goes free, the lend counts for nothing, and the run that takes the file is counted. The count of
a kind is each held place file that no live lend gives away; a take takes the first free file of
`1 ... places + live lends`, so a number is a file's name, and the count is the rule.

Only the oldest live lend on each free serial lock can reserve a place. Those lends reserve
in order of age, up to the number of places that active runs leave free. Their reservations
count as held before a run in the line can start. The release before globs `places/*.lock`
only, so it sees no lend, and counts a lent place as held: it waits longer, and never passes
its count.
"""

from itertools import islice
from operator import attrgetter
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.kernel import locks
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

FOLDER = "lent"
LOCK = ".lock"
# The lend that began first, then the lower process id and place number.
BEGAN = attrgetter("since", "pid", "place")


class Lent(Frozen, frozen=True, kw_only=True):
    """One lend, as its file holds it: the process that waits, the place it lends, the process
    that holds that place, the serial lock it waits for, and when the lend began (seconds of the
    epoch)."""

    pid: int
    place: int
    holder: int
    lock: str
    since: float


class Count(Frozen, frozen=True, kw_only=True):
    """The limit, active places, live lends, and reservations of one kind at a look."""

    slots: int
    active: int
    lends: tuple[Lent, ...]
    reservations: frozenset[int]

    @property
    def held(self) -> int:
        """The places that a run in the line cannot take."""
        return self.active + len(self.reservations)

    def admits(self, lent: Lent) -> bool:
        """A live lend needs a reservation. A wait whose holder died can still finish when
        a place remains free after the live returns reserve theirs."""
        if not self.slots:
            return True
        if lent in self.lends:
            return lent.place in self.reservations
        return self.held < self.slots


def numbered(folder: Path) -> dict[int, int]:
    """Each held place file of `folder` by its number, with the process its file names (0 for
    none)."""
    found: dict[int, int] = {}
    for path in sorted(folder.glob(f"*{LOCK}")):
        with locks.tried(path) as stream:
            if stream is None and path.stem.isdigit():
                text = path.read_text(encoding="utf-8").strip()
                pid = int(text) if text.isdigit() else 0
                found[int(path.stem)] = pid
    return found


def live(folder: Path, files: Mapping[int, int]) -> tuple[Lent, ...]:
    """The live lends of the places of `folder`, whose held places are `files`: each held lend
    file whose holder still holds the place it names."""
    lends: list[Lent] = []
    for path in sorted((folder / FOLDER).glob(f"*{LOCK}")):
        with locks.tried(path) as stream:
            text = path.read_bytes() if stream is None else b""
        try:
            lent = msgspec.json.decode(text, type=Lent)
        except msgspec.DecodeError:
            continue
        if files.get(lent.place) == lent.holder:
            lends.append(lent)
    return tuple(lends)


def free(lock: Path) -> bool:
    """Whether nobody holds the serial lock `lock`, tried for a moment as a place is; a lock
    that cannot be opened is not free."""
    try:
        with locks.tried(lock) as stream:
            return stream is not None
    except OSError:
        return False


def reserved(lends: Iterable[Lent], capacity: int) -> frozenset[int]:
    """The oldest live lend on each free lock, up to the capacity, in order of age."""
    oldest: dict[str, Lent] = {}
    for lent in sorted(lends, key=BEGAN):
        oldest.setdefault(lent.lock, lent)
    firsts = oldest.values()
    eligible = (first.place for first in firsts if free(Path(first.lock)))
    return frozenset(islice(eligible, capacity))


def counted(folder: Path, slots: int) -> Count:
    """Count active places and reserve room for returns, under `load.lock`. With no limit
    every eligible return has room."""
    files = numbered(folder)
    lends = live(folder, files)
    active = len(files) - len({lent.place for lent in lends})
    capacity = max(slots - active, 0) if slots else len(lends)
    return Count(
        slots=slots,
        active=active,
        lends=lends,
        reservations=reserved(lends, capacity),
    )


def placed(
    folders: Iterable[Path], pids: tuple[int, ...]
) -> tuple[Path, int, int] | None:
    """The place of the first of `pids` that holds one in `folders`: its folder, its number and
    its holder; None when none of them holds one."""
    found: dict[int, tuple[Path, int, int]] = {}
    for folder in folders:
        for number, pid in numbered(folder).items():
            found.setdefault(pid, (folder, number, pid))
    holding = (found[one] for one in pids if one in found)
    return next(holding, None)
