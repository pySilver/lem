"""The backlog as the board server keeps it between its pages, read again only when an item or a
file its `where` names moved (`read.py`). A read of the whole backlog took 9.7 ms of a panel's
113 ms on the owner's board (measured 2026-12-01).

The stamps are read before the items, so a write between the two makes the next page read again.
The paths come from the items kept before, so new paths cost one more read. A stamp of device,
inode, size, change time and modification time misses a write of the same size within one tick
of a coarse clock, and a changed link above a file that leads to the same file or to another
missing path.
"""

import contextlib
from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.board.views.backlog import read as reading
from lem.board.views.backlog_read import Shelved

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from datetime import datetime
    from pathlib import Path

    from lem.board.views.ask import Ask
    from lem.board.views.backlog_read import Entry
    from lem.board.views.world import Place

# A file's path, its device and inode, and its size, change time and modification time in ns.
type Facts = tuple[str, tuple[int, int], tuple[int, int, int]]
type Stamp = tuple[Facts, ...]


@dataclass
class Shelf:
    """The items of the backlog as last read, with the stamp read before them; none at first."""

    kept: tuple[Stamp, tuple[Entry, ...]] | None = None

    def read(self, checkout: Path, place: Place, now: datetime) -> Shelved:
        """The backlog of the main checkout `checkout` at the minute `now`, as kept while no
        file of it moved, with no answer of git."""
        before = self.kept
        stamp = stamp_of(checkout, place.backlog, before[1] if before else ())
        if before is None or before[0] != stamp:
            shelved = reading.read(checkout, place, now)
            self.kept = (stamp, shelved.entries)
            return shelved
        return Shelved(folder=place.backlog, entries=before[1], read=now)


def shelved(checkout: Path, ask: Ask) -> Shelved:
    """The backlog of a page: as the board server keeps it, else read now."""
    if ask.shelf is None:
        return reading.read(checkout, ask.place, ask.clock.now)
    return ask.shelf.read(checkout, ask.place, ask.clock.now)


def stamp_of(checkout: Path, folder: str, entries: Iterable[Entry]) -> Stamp:
    """The stamp of the backlog's items in `folder`, and of each file that an item of
    `entries` names in its `where`."""
    found = map(stamped, paths(checkout, folder, entries))
    return tuple(sorted(filter(None, found)))


def paths(checkout: Path, folder: str, entries: Iterable[Entry]) -> Iterator[Path]:
    """The files the read of the backlog reads: the items of `folder`, and the file each
    item's `where` names."""
    yield from (checkout / folder).glob(reading.PATTERN)
    for entry in entries:
        named = (entry.where or "").partition(":")[0].strip()
        if named:
            yield checkout / named


def stamped(path: Path) -> Facts | None:
    """The stamp of the file at `path`, of the one a link leads to, as the read follows it; of
    the link itself when it leads nowhere; None when there is nothing there."""
    for follow in (True, False):
        with contextlib.suppress(OSError):
            facts = path.stat(follow_symlinks=follow)
            where = (facts.st_dev, facts.st_ino)
            return (
                str(path),
                where,
                (facts.st_size, facts.st_ctime_ns, facts.st_mtime_ns),
            )
    return None
