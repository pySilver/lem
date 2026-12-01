"""The boards the server keeps, one for each workspace of this machine, and the watch that keeps
them current: a loop of the server's life (`life.py`) that reads every workspace's board again
each `TICK_SECONDS` (`kept.py` says what a tick reads), and its counts for the switcher.

A page, a task frame and a stream take a workspace's board from here, and a change reaches them
as a new `Kept.version`: memory, read with no file and no git. While the watch runs, a request
reads no workspace's board itself (a request that shows a task still reads the stamps of that
task's files and its branch's tip, `stamps.py`, and a page that draws it that task's branch at
that tip, `workspace.py`), with two
exceptions that read its workspace's board at once, as a tick would: an act of the board, after
its write and before its answer (`renew`), so the page it leads to draws what it wrote; and a
request for a task the kept board does not hold whose record is on disk, as one a terminal just
opened (`holds`). Before the first tick, and in a server with no life (a test's app), a request
reads the board of its own workspace at once.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from threading import Lock
from time import monotonic
from typing import TYPE_CHECKING

from lem.board import count_look, counts, turns, workspaces
from lem.board.duties import context
from lem.board.pages import kept, live
from lem.board.views.backlog.kept import Shelf

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from lem.store.places import Workspace

# How often the watch reads every workspace's files and branch tips, in seconds: the plan's
# guess inside the 5 s of its criteria (docs/plans/2026-11-29-board-card-opens-at-once.md).
TICK_SECONDS = 1.0
REFRESH_SECONDS = kept.REFRESH_SECONDS
NAME = "the watch of the boards"


@dataclass
class Keeper:
    """One workspace's board, read under its lock, its counts with the version and the moment
    they were counted at, and its backlog as its pages last read it (`backlog/kept.py`)."""

    lock: Lock = field(default_factory=Lock)
    board: kept.Kept | None = None
    count: counts.Count = field(default_factory=counts.Count)
    counted: tuple[str, float] = ("", 0)
    shelf: Shelf = field(default_factory=Shelf)

    def read(
        self, space: Workspace, home: Path, environ: Mapping[str, str]
    ) -> kept.Kept:
        """Read the workspace's board again, as one tick does."""
        with self.lock:
            before = self.board
            here = before.found.here if before else context.bound(space, environ, home)
            tick = kept.Tick(
                before=before, here=here, home=home, environ=environ, now=monotonic()
            )
            self.board = tick.kept(live.revision(space.state))
            return self.board

    def counts_now(self) -> counts.Count:
        """The workspace's counts, counted again when its board changed or they grew old."""
        board = self.board
        now = monotonic()
        if board is not None and self.due(board.version, now):
            self.count = counted(board)
            self.counted = (board.version, now)
        return self.count

    def due(self, version: str, now: float) -> bool:
        """Whether the counts kept are of another version, or older than `counts.FRESH`."""
        before, at = self.counted
        return before != version or now - at >= counts.FRESH


def counted(board: kept.Kept) -> counts.Count:
    """The counts of a kept board, or why they could not be counted."""
    try:
        return counts.count_of(count_look.from_kept(board.found))
    except counts.FAILED as error:
        return counts.Count(problem=str(error))


def holds(board: kept.Kept, state: Path, slug: str | None) -> bool:
    """Whether the kept board can draw the task `slug`: always for no task, and for a task when
    the board has it, readable or not, or when `state` holds no record of it, which the page
    then says is not found."""
    return not slug or board.has(slug) or not kept.recorded(state, slug)


def renew(boards: Observations, space: Workspace) -> None:
    """Read the workspace's board again now, after a write of the board's own act, so the next
    request draws what the act wrote with no wait for the watch's tick. With no watch, a request
    reads its board itself, so there is nothing to renew."""
    if boards.running:
        boards.read(space, boards.keeper(space))


@dataclass
class Observations:
    """Every workspace's board on this server, and whether the watch keeps them."""

    home: Path
    environ: Mapping[str, str]
    host: str
    tally: counts.Counts
    keepers: defaultdict[Path, Keeper] = field(
        default_factory=lambda: defaultdict(Keeper)
    )
    lock: Lock = field(default_factory=Lock)
    running: bool = False
    looks: Callable[[], None] | None = None

    def of(self, space: Workspace, slug: str | None = None) -> kept.Kept:
        """The workspace's board: the watch's while it runs and it holds the task `slug` that
        a request names, else read now."""
        keeper = self.keeper(space)
        board = keeper.board
        if self.running and board is not None and holds(board, space.state, slug):
            return board
        return self.read(space, keeper)

    def keeper(self, space: Workspace) -> Keeper:
        """The keeper of one workspace, made at its first read."""
        with self.lock:
            return self.keepers[space.checkout]

    def read(self, space: Workspace, keeper: Keeper) -> kept.Kept:
        """Read one workspace's board, and keep its counts for every page's switcher."""
        board = keeper.read(space, self.home, self.environ)
        self.tally.keep(space, keeper.counts_now())
        return board

    def tick(self) -> None:
        """Read the board of every workspace on the machine's list, and forget the boards of
        those taken off it, which a request then reads itself; from the first tick on, a request
        takes the boards as the watch keeps them. Then it starts the looks at the joined
        computers that are due (`looks`, the peers' add-on), and waits for none. A workspace that
        fails is the loop's problem after the others were read."""
        self.running = True
        failed: list[Exception] = []
        listed = self.listed()
        for space in listed:
            try:
                self.read(space, self.keeper(space))
            except counts.FAILED as error:
                failed.append(error)
        self.forget({each.checkout for each in listed})
        if self.looks is not None:
            self.looks()
        if failed:
            raise failed[0]

    def listed(self) -> list[Workspace]:
        """The workspaces on the machine's list whose checkout still has Lem set up."""
        names = (
            name
            for name, _ in workspaces.named(workspaces.listed(self.home), self.host)
        )
        found = (workspaces.found(self.home, self.host, name) for name in names)
        return [space for space in found if space is not None]

    def forget(self, kept: set[Path]) -> None:
        """Drop the board of every workspace but those of `kept`."""
        with self.lock:
            for checkout in set(self.keepers) - kept:
                self.keepers.pop(checkout)

    def turn(self) -> turns.Turn:
        """The watch as a loop of the server's life."""
        return turns.Turn(name=NAME, every=TICK_SECONDS, step=self.tick)
