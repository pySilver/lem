"""The board server's look at Lem's releases on GitHub, at most once an hour, and the record of
its last answer, `release-look.json` in Lem's home folder (`docs/plans/2026-12-13-board-offers-
the-new-release-with-its-changelog.md`, task 1; criteria 1, 9 and 10).

A loop of the server's life steps every EVERY seconds and asks GitHub only when the record's
`asked` is an hour old or more, or there is no record: the hour counts from the last ask, success
or failure, across restarts of the server, so a restart neither asks again within the hour nor
waits a second hour (`turns.kept_up` waits a whole period before each step, which an hourly
period would add to the hour). The ask runs in the loop's worker thread, never in a page's
request. The ask, its record and the rule of where Lem asks nothing are `app/update/look.py`,
through which `lem update` asks at its start too; a failed ask here is one line in the server's
log.

The sidebar's notice of a newer release (`views/frame/notices.py`) reads what the loop holds,
`HELD`, and never the installs or GitHub: a read of the installs runs Codex's lists as processes
(`app/update/installs.py`), which no page load waits for. The loop reads the installs again only
when what they rest on moved: at its first step, after each ask (the record's `asked`: the
look's own once an hour, and the ask of `lem update` at its start), and at the start and the end
of each update (the attempt and the end in `update.json`). A change of an install that no record
shows, such as a plugin update typed by hand, reaches the notice at the next hourly ask.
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
from lem.model.update.news import Installs, News, news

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
    from (None with none), and what those installs were read on. One is the server's (`HELD`),
    told apart by its identity."""

    key: Key | None = None
    ready: Ready | None = None
    lock: threading.Lock = field(default_factory=threading.Lock)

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


def news_of(
    home: Path,
    environ: Mapping[str, str],
    facts: Installs,
    package: Path = paths.PACKAGE,
) -> News | None:
    """The newer release for this Mac by the rule of `model/update/news.py`, over the record's
    last answer and the installs `facts`; None with no record, or where Lem asks nothing."""
    quiet = release_record.quiet(home, environ, package)
    found = None if quiet else release_record.read(home)
    return None if found is None else news(found.releases, facts)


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
        if release_record.quiet(self.home, self.environ, self.package):
            self.held.kept(None, None)
            return
        moment = self.now()
        facts = None
        if due(release_record.read(self.home), moment):
            facts = installs.read(self.environ)
            self.asked(facts, moment)
        look = release_record.read(self.home)
        key = key_of(look, update_record.read(self.home))
        if not self.held.stale(key):
            return
        facts = facts or installs.read(self.environ)
        self.held.kept(key, ready_of(look, facts))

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
