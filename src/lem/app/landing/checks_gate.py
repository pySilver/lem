"""The gate before a counted test run: the first command of a landing's checks, the polish pass's
check of the criteria, a sync's checks, and the command of `lem fence` or `lem serial`
(`land.wait_for_load` and `gate_look` on `main`).

A run waits until it is first of its kind in the machine's one line of the runs that wait
(`model/landing/checks_line.py`), a place of its kind is free (`load.slots` for the landings, and
as many again for the test runs), and the machine's load average is under this machine's start
number (`load.start`), of any repository. A landing also waits for its turn to start: no sooner
than a minute after the last landing started (`model/landing/checks_spacing.py`, the moment in
`load.last`, `checks_started.py`), and a landing behind a first that waits for its turn alone
waits for its turn too; a test run is not spaced. A test run never waits behind a landing, nor
for a landing's place. It then takes its place (`checks_place.py`) and holds it until the run ends
(`freed`), but while a wait of the run for the serial lock lends it (`checks_lend.py`), which
takes it back before any run in the line. It is in
the line from its first look to its start, by its own locked file (`checks_queue.py`), and leaves
it in a `finally` when its wait ends in any other way. The numbers are read again at each look,
so that a run that waits takes the developer's new numbers, or starts at once when he took both
away. A run inside a run that holds a place neither waits nor takes one. Each change of why it
waits, and each five minutes of the same, is told to the gate's teller (`checks_tellers.py`): a
landing's checks (`landing`) tell the task's journal; a test run of a task's agent is a `Gate`
with `test` and the teller `checks_tellers.Spoken`, and tells its agent on standard error.
"""

import contextlib
import dataclasses
import os
import time
from typing import TYPE_CHECKING

from lem.app.landing import (
    checks_place,
    checks_queue,
    checks_started,
    checks_tellers,
    checks_wanted,
)
from lem.kernel import clock, folders, locks
from lem.model.landing import checks_line, checks_said, checks_spacing
from lem.settings.load import machine_of

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.store import places

# How often a run that waits looks again, and after how long the same wait is told again, in
# seconds (`LOAD_LOOK` and `LOAD_SAY` on `main`).
LOOK = 15.0
SAY = 300.0
LINE = "load.line"
LOCK = "load.lock"


def load_now() -> float:
    """The machine's load average of the last minute, as `uptime` gives it."""
    return round(os.getloadavg()[0], 1)


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Gauges:
    """What the gate reads of the machine: its load average, the clock in seconds of the
    epoch, and the pause between two looks. A test gives its own."""

    load: Callable[[], float] = load_now
    clock: Callable[[], float] = time.time
    sleep: Callable[[float], None] = time.sleep


def levels_of(home: Path) -> tuple[float, int]:
    """This machine's start number and the places of each kind, `[load] start` and `slots` of
    its settings (`settings/machine.py`, Lem's 40 and 2 when it sets none); 0 takes each away."""
    load = machine_of(home, os.environ).load
    return load.start, load.slots


@dataclasses.dataclass(kw_only=True, slots=True)
class Gate:
    """One run's wait at the gate: the task, the main checkout of its repository, who hears of
    its wait, whether it is a test run of a task's agent rather than a landing's checks, the
    machine's gauges, its place in the line while it waits, the last wait it told with its
    moment, and the place of the machine it holds once it starts."""

    slug: str
    repo: Path
    teller: checks_tellers.Teller
    test: bool = False
    gauges: Gauges = dataclasses.field(default_factory=Gauges)
    own: checks_queue.Own | None = None
    said: tuple[object, float] | None = None
    place: checks_place.Held | None = None

    def passed(self) -> bool:
        """Wait until the run may start, and hold its place when the machine counts them, until
        `freed`; whether it waited. A run inside a run that holds a place starts at once."""
        home = folders.home_for_writing(os.environ)
        if checks_place.inside(home, home / LOCK):
            return False
        with contextlib.ExitStack() as leaving:
            leaving.callback(self.left)
            while True:
                if self.looked(home).go:
                    return self.said is not None

    def freed(self) -> None:
        """Give the run's place back, however the run ended; nothing when it holds none."""
        held = self.place
        self.place = None
        if held is not None:
            home = folders.home_for_writing(os.environ)
            with locks.held(home / LOCK):
                _, slots = levels_of(home)
                held.freed(home, clock.of_seconds(self.gauges.clock()), slots)

    def left(self) -> None:
        """The run leaves the line, when it is in it."""
        if self.own is not None:
            checks_queue.leave(self.own)
            self.own = None

    def looked(self, home: Path) -> checks_line.Look:
        """One look under the hold of `load.lock`, with the numbers in force at that moment,
        where a start takes its place; a wait is told, and paused until the next look, or until
        the turn of a landing that waits for it. With no count and no start number the run
        starts at once."""
        with locks.held(home / LOCK):
            start, slots = levels_of(home)
            if not (start or slots):
                return checks_line.Look(go=True)
            levels = (self.gauges.load(), start)
            found = seen(self, home, levels, slots)
            if found.look.go:
                self.place = started(self, home, slots)
        if found.look.go:
            found.admitted()
        else:
            self.tell(found.wait(levels, slots), found.position)
            self.gauges.sleep(checks_spacing.pause(found.look, LOOK))
        return found.look

    def joined(self, home: Path) -> checks_queue.Own:
        """The run's place in the line, taken at its first look."""
        if self.own is None:
            entry = checks_line.Entry(
                task=self.slug,
                repo=str(self.repo),
                since=self.gauges.clock(),
                test=self.test,
            )
            self.own = checks_queue.joined(home / LINE, entry, os.getpid())
        return self.own

    def fresh(self, key: tuple[object, ...], now: float) -> bool:
        """Whether the wait `key` is the one told last, less than SAY seconds ago."""
        said = self.said
        if said is None or said[0] != key:
            return False
        return now - said[1] < SAY

    def tell(self, wait: checks_said.Wait, position: int) -> None:
        """A new wait to the teller when its reason, the first in the line or the run's place
        changed, or after SAY seconds of the same."""
        now = self.gauges.clock()
        key = (*checks_tellers.told_as(wait), position)
        if self.fresh(key, now):
            return
        self.said = (key, now)
        self.teller.told(wait, position, now)


def seen(
    gate: Gate, home: Path, levels: checks_line.Levels, slots: int
) -> checks_wanted.Seen:
    """One look of the run of `gate` under the hold of `load.lock`: the line, the places of its
    kind and, for a landing under a start number, the gap since the last landing started."""
    room = checks_place.room(home, slots, test=gate.test)
    gap = None
    if levels[1] and not gate.test:
        gap = checks_started.gap_of(home, gate.gauges.clock())
    return checks_wanted.seen(home / LINE, gate.joined(home), levels, room, gap)


def started(gate: Gate, home: Path, slots: int) -> checks_place.Held | None:
    """The start of the run of `gate` under the hold of `load.lock`: it takes its place, when the
    machine counts them, and a landing writes the moment of its start (`checks_started.py`), also
    when the machine counts no places."""
    now = gate.gauges.clock()
    line = checks_place.Logged(
        at=clock.of_seconds(now),
        act="take",
        place=0,
        held=0,
        places=slots,
        kind="test" if gate.test else "landing",
        task=gate.slug,
        repo=str(gate.repo),
        pid=os.getpid(),
    )
    held = checks_place.taken(home, slots, line)
    if not gate.test:
        repo = str(gate.repo)
        last = checks_spacing.LastStart(at=now, task=gate.slug, repo=repo)
        checks_started.wrote(home, last)
    return held


def landing(slug: str, workspace: places.Workspace, run: str | None = None) -> Gate:
    """The wait of a landing's checks, told in the task's journal and tied to its run."""
    teller = checks_tellers.Journal(state=workspace.state, slug=slug, run=run)
    return Gate(slug=slug, repo=workspace.checkout, teller=teller)
