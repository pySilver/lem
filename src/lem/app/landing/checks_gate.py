"""The gate before a counted test run: the first command of a landing's checks, the polish pass's
check of the criteria when the criteria name a test, a sync's checks, and the command of
`lem fence` or `lem serial`.

A run waits until it is first of its kind in the machine's one line of the runs that wait
(`model/landing/checks_line.py`) and a place of its kind is free (`load.slots` for the landings,
and as many again for the test runs), of any repository: its place and its turn alone decide,
and the machine's load decides no start, nor does the moment the last landing started. A test
run never waits behind a landing at the gate. A run takes its place (`checks_place.py`) and holds
it until the run ends (`freed`), except while it lends the place during a wait for the serial
lock (`checks_lend.py`); a take that finds the count full again, since a lend ended after the
look, leaves the run waiting for a place. It is in the line from its first look to its start, by
its own locked file (`checks_queue.py`), and leaves it in a `finally` when its wait ends in any
other way. A run that waits pauses up to `LOOK` seconds after a look, in steps of `TICK`, and
looks again at the first step after which a sign of its kind changed (`checks_signs.py`): a
place of its kind can have freed, or a run before it can have left the line; so it starts within
about a second of the free, and within `LOOK` seconds when it misses it. The count is read again
at each look, so that a run that waits takes the developer's new count, or starts at once when
he set it to 0. A run inside a run that holds a place neither waits nor takes one. Each change of
why it waits, and each five minutes of the same, is told to the gate's teller
(`checks_tellers.py`): a landing's checks (`landing`) tell the task's journal, with the load at
that look, which the wait records and which decides nothing; a test run of a task's agent, and
the run of `lem criteria red`, is a `Gate` with `test` and the teller `checks_tellers.Spoken`, and
tells its agent on standard error.
"""

import contextlib
import dataclasses
import os
import time
from typing import TYPE_CHECKING

from lem.app.landing import (
    checks_place,
    checks_queue,
    checks_signs,
    checks_tellers,
    checks_wanted,
)
from lem.kernel import clock, folders, locks
from lem.model.landing import checks_line, checks_said
from lem.settings.load import machine_of

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.store import places

# The longest pause of a run that waits between two looks, its step, after which it reads the
# signs of its kind, and after how long the same wait is told again, in seconds. The step is a
# guess (the plan of test-run-starts-when-place-frees, 2026-12-12): it leaves 0.75 s of a second
# for the look and for the looks of the runs before it.
LOOK = 15.0
TICK = 0.25
SAY = 300.0
LINE = "load.line"
LOCK = "load.lock"


def load_now() -> float:
    """The machine's load average of the last minute, as `uptime` gives it: a wait records it,
    and no start reads it."""
    return round(os.getloadavg()[0], 1)


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Gauges:
    """What the gate reads of the machine: its load average, which a wait records, the clock in
    seconds of the epoch, and a pause: one step of the gate's pause between two looks, or the
    whole `LOOK` between two looks of a lend's wait (`checks_lend.py`). A test gives its own."""

    load: Callable[[], float] = load_now
    clock: Callable[[], float] = time.time
    sleep: Callable[[float], None] = time.sleep


def slots_of(home: Path) -> int:
    """This machine's places of each kind, `[load] slots` of its settings
    (`settings/machine.py`, Lem's default when it sets none); 0 counts none, and every run
    starts at once."""
    return machine_of(home, os.environ).load.slots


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
                slots = slots_of(home)
                held.freed(home, clock.of_seconds(self.gauges.clock()), slots)

    def left(self) -> None:
        """The run leaves the line, when it is in it."""
        if self.own is not None:
            checks_queue.leave(self.own)
            self.own = None

    def looked(self, home: Path) -> checks_line.Look:
        """One look under the hold of `load.lock`, with the count in force at that moment,
        where a start takes its place; a take that finds the count full makes it a wait for a
        place. The signs of its kind are noted under the same hold before the look reads the
        line and the places, so that each run and holder the look counts is in the note; a wait
        is told and paused until the next look (`paused`). No count: the run starts at once."""
        with locks.held(home / LOCK):
            slots = slots_of(home)
            if not slots:
                return checks_line.Look(go=True)
            signs = noted(self, home)
            found = seen(self, home, slots)
            if found.look.go:
                self.place = started(self, home, slots)
                if self.place is None:
                    found = found.full(
                        checks_place.held_of(home, slots, test=self.test)
                    )
        if found.look.go:
            found.admitted()
        else:
            self.tell(found.wait(self.gauges.load(), slots), found.position)
            paused(self.gauges.sleep, signs)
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


def noted(gate: Gate, home: Path) -> checks_signs.Signs:
    """The signs of the kind of the run of `gate`, noted under the hold of `load.lock` before
    its look reads the line and the places: a run that leaves the line, or a holder that ends,
    during the look or between the look and the pause then changes a sign of the note."""
    return checks_signs.noted(home, home / LINE, test=gate.test)


def paused(sleep: Callable[[float], None], signs: checks_signs.Signs) -> None:
    """The pause of a run that waits, in steps of `TICK` through `sleep`: it ends at the first
    step after which a sign of the run's kind changed since its look (`signs`), and at the
    latest when the steps add up to `LOOK`, the last one the rest. The time is the sum of the
    steps, not the clock's."""
    left = LOOK
    while left > 0:
        step = min(TICK, left)
        sleep(step)
        left -= step
        if signs.changed():
            return


def seen(gate: Gate, home: Path, slots: int) -> checks_wanted.Seen:
    """One look of the run of `gate` under the hold of `load.lock`: the line and the places of
    its kind."""
    room = checks_place.room(home, slots, test=gate.test)
    return checks_wanted.seen(home / LINE, gate.joined(home), room)


def started(gate: Gate, home: Path, slots: int) -> checks_place.Held | None:
    """The start of the run of `gate` under the hold of `load.lock`: it takes its place; None
    when the count, read again, admits no run (`checks_place.taken`)."""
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
    return checks_place.taken(home, slots, line)


def landing(slug: str, workspace: places.Workspace, run: str | None = None) -> Gate:
    """The wait of a landing's checks, told in the task's journal and tied to its run."""
    teller = checks_tellers.Journal(state=workspace.state, slug=slug, run=run)
    return Gate(slug=slug, repo=workspace.checkout, teller=teller)
