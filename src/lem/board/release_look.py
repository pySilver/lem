"""The board server's look at Lem's releases on GitHub, in a worker at most once an hour. The
hour counts from the last ask in `release-look.json`, failed or not, across restarts; the loop
steps more often, so its first wait adds no second hour (`turns.kept_up`).

The sidebar reads `HELD`, since no page may wait for Codex to list the installs. The installs
are read one read at a time: at the first step, after an ask, and at each update's start and
end. Those marks are read first, so an old list never counts for a finished update. A change
made by hand shows at the next hourly ask.

`Looker.caught_up` lets the overlay read the list again after an update before it reloads the
page, so the sidebar no longer offers the installed release.
"""

import os
import threading
from dataclasses import dataclass, field
from datetime import timedelta
from typing import TYPE_CHECKING

from lem.adapters import github_releases
from lem.app.update import installs
from lem.app.update import look as release_record
from lem.app.update import record as update_record
from lem.board.handover import say
from lem.board.turns import Turn
from lem.board.views.world import Ready
from lem.kernel import clock, paths
from lem.model.update.news import Installs, news

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from datetime import datetime
    from pathlib import Path

    import httpx

# How often the loop reads the record, in seconds. A guess: a minute late on an hour is nothing,
# and a step reads two small files.
EVERY = 60.0
# The time between two asks. A guess of the owner's ask ("at most once an hour").
HOUR = timedelta(hours=1)
NAME = "the look at Lem's releases"

# What the installs were last read on: the record's `asked`, and the attempt and the end of the
# last update.
type Key = tuple[object, ...]


@dataclass(eq=False)
class Held:
    """What the server holds for the notice: the newer release with the installs it was read
    from (None with none), what those installs were read on, and the lock of one read of the
    installs at a time. One is the server's (`HELD`), told apart by its identity."""

    key: Key | None = None
    ready: Ready | None = None
    lock: threading.Lock = field(default_factory=threading.Lock)
    reading: threading.Lock = field(default_factory=threading.Lock)

    def kept(self, key: Key | None, ready: Ready | None) -> None:
        """Hold `ready`, read on `key`."""
        with self.lock:
            self.key = key
            self.ready = ready

    def stale(self, key: Key) -> bool:
        """Whether the installs were last read on another key than `key`."""
        with self.lock:
            return self.key != key

    @property
    def shown(self) -> Ready | None:
        """The newer release the notice shows, if any."""
        with self.lock:
            return self.ready

    @property
    def mark(self) -> str:
        """What a page's version reads of the notice (`pages/live.py`), so that an open page
        moves when the notice comes, goes or changes."""
        ready = self.shown
        return "" if ready is None else repr(ready)


HELD = Held()


def due(look: release_record.Look | None, now: datetime) -> bool:
    """Whether the look asks at `now`: with no record, or an `asked` an hour old or more; an
    `asked` later than `now`, after the clock went back, asks too."""
    return look is None or not look.asked <= now < look.asked + HOUR


def key_of(look: release_record.Look | None, run: update_record.Run | None) -> Key:
    """What the installs rest on now: the last ask, and the last update's attempt and end."""
    asked = None if look is None else look.asked
    if run is None:
        return (asked,)
    return (asked, run.attempt, run.ended)


def ready_of(look: release_record.Look | None, facts: Installs) -> Ready | None:
    """The newer release of the record's last answer for the installs `facts`, with them."""
    found = None if look is None else news(look.releases, facts)
    return None if found is None else Ready(news=found, installs=facts)


@dataclass(frozen=True, kw_only=True)
class Looker:
    """The look of the server of Lem's home folder `home`, with the server's environment, its
    package, the transport of its requests (a stand-in one in a test), its clock, and what it
    holds for the notice."""

    home: Path
    environ: Mapping[str, str]
    package: Path = paths.PACKAGE
    transport: httpx.BaseTransport | None = None
    now: Callable[[], datetime] = clock.now
    held: Held = HELD

    def step(self) -> None:
        """One step: ask when the look is due here, a failed ask one line in the log; then
        read the installs again for the notice when what they rest on moved."""
        if self.quiet():
            return
        moment = self.now()
        if due(release_record.read(self.home), moment):
            self.asked(installs.read(self.environ), moment)
        self.read_again()

    def caught_up(self) -> bool:
        """Whether the notice rests on what the records say now, after a read of the installs
        here when it does not and no other read runs: the update's state asks it once an
        update ended. Where Lem asks nothing, the notice is none, and so up to date."""
        return self.quiet() or self.read_again(wait=False)

    def quiet(self) -> bool:
        """Whether Lem asks nothing here (`look.quiet`); then the notice shows nothing."""
        if release_record.quiet(self.home, self.environ, self.package):
            self.held.kept(None, None)
            return True
        return False

    def read_again(self, *, wait: bool = True) -> bool:
        """Read the installs again for the notice when what they rest on moved, the key first
        and the installs after it. With `wait` false, a read that runs already is left to end,
        and the answer is False; else True, the notice resting on the key read here. Two
        reads that start at one moment both run, one after the other."""
        if not wait and self.held.reading.locked():
            return False
        with self.held.reading:
            look = release_record.read(self.home)
            key = key_of(look, update_record.read(self.home))
            if self.held.stale(key):
                self.held.kept(key, ready_of(look, installs.read(self.environ)))
        return True

    def asked(self, facts: Installs, moment: datetime) -> None:
        """Ask GitHub at `moment` for the releases down to the oldest of `facts`; a failed ask
        is one line in the log."""
        try:
            release_record.looked(self.home, facts, moment, self.transport)
        except github_releases.Unanswered as error:
            say(f"{NAME} got no answer, and the board keeps the last one: {error}")


def turn(home: Path) -> Turn:
    """The look as a loop of the server's life: a step every EVERY seconds."""
    looker = Looker(home=home, environ=os.environ)
    return Turn(name=NAME, every=EVERY, step=looker.step)
