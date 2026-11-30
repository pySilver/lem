"""The load gate before the first command of the checks (`land.wait_for_load` and `gate_look`
on `main`).

A run waits until it is first in the machine's one line of the runs that wait
(`model/landing/checks_line.py`), the machine's load average is under this machine's start
number, and a minute passed since the last start under the gate, of any repository. It is in
the line from its first look to its start, by its own locked file (`checks_queue.py`), and
leaves it in a `finally` when its wait ends in any other way. The number is read again at each
look, so that a run that waits takes the developer's new number, or starts at once when he took
the gate away. Each change of why it waits, and each five minutes of the same, is told to the
gate's teller (`checks_tellers.py`): a landing's checks (`landing`) tell the task's journal; a
test run of a task's agent, which `lem fence` holds, is a `Gate` with `test` and the teller
`checks_tellers.Spoken`, and tells its agent on standard error.
"""

import contextlib
import dataclasses
import os
import time
from typing import TYPE_CHECKING

from lem.app.landing import checks_queue, checks_tellers, checks_wanted
from lem.kernel import folders, locks
from lem.model.landing import checks_line, checks_said
from lem.settings.load import machine_of

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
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


def start_of(home: Path) -> float | None:
    """This machine's start number, `[load] start` of its settings (`settings/machine.py`,
    Lem's 40 when it sets none); None for 0, when the developer took the gate away."""
    start = machine_of(home, os.environ).load.start
    return start or None


@dataclasses.dataclass(kw_only=True, slots=True)
class Gate:
    """One run's wait at the gate: the task, the main checkout of its repository, who hears of
    its wait, whether it is a test run of a task's agent rather than a landing's checks, the
    machine's gauges, its place in the line while it waits, and the last wait it told with its
    moment."""

    slug: str
    repo: Path
    teller: checks_tellers.Teller
    test: bool = False
    gauges: Gauges = dataclasses.field(default_factory=Gauges)
    own: checks_queue.Own | None = None
    said: tuple[object, float] | None = None

    def passed(self) -> bool:
        """Wait until the run may start; whether it waited."""
        home = folders.home_for_writing(os.environ)
        with self.placed():
            while True:
                start = start_of(home)
                if start is None or self.looked(home, start).go:
                    return self.said is not None

    @contextlib.contextmanager
    def placed(self) -> Generator[None]:
        """The run leaves the line however its wait ends."""
        try:
            yield
        finally:
            self.left()

    def left(self) -> None:
        """The run leaves the line, when it is in it."""
        if self.own is not None:
            checks_queue.leave(self.own)
            self.own = None

    def looked(self, home: Path, start: float) -> checks_line.Look:
        """One look under the hold of `load.lock`; a wait is told, and paused."""
        levels = (self.gauges.load(), start)
        with locks.held(home / LOCK) as stream:
            own = self.joined(home)
            now = self.gauges.clock()
            found = checks_wanted.seen(stream, home / LINE, own, levels, now)
            if found.look.go:
                self.left()
        if found.look.go:
            found.admitted()
        else:
            self.tell(waiting(found, levels), found.position)
            self.gauges.sleep(pause(found.look))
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


def landing(slug: str, workspace: places.Workspace, run: str | None = None) -> Gate:
    """The wait of a landing's checks, told in the task's journal and tied to its run."""
    teller = checks_tellers.Journal(state=workspace.state, slug=slug, run=run)
    return Gate(slug=slug, repo=workspace.checkout, teller=teller)


def waiting(found: checks_wanted.Seen, levels: tuple[float, float]) -> checks_said.Wait:
    """Why a run waits, from its look."""
    load, start = levels
    look = found.look
    return checks_said.Wait(
        load=load,
        start=start,
        after=look.after,
        behind=look.behind,
        behind_repo=look.behind_repo,
        why=look.why,
        unread=found.unread,
        test=look.test,
    )


def pause(look: checks_line.Look) -> float:
    """The pause before the next look: LOOK, or less when the minute after the last start ends
    sooner, and at least one second."""
    if look.reason != "after" or look.gap is None:
        return LOOK
    return min(LOOK, max(1.0, checks_line.SPACING - look.gap))
