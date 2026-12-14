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
"""

import os
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING

from lem.adapters import github_releases
from lem.app.update import installs
from lem.app.update import look as release_record
from lem.board.handover import say
from lem.board.turns import Turn
from lem.kernel import clock, paths
from lem.model.update.news import Installs, News, news

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from datetime import datetime
    from pathlib import Path

    import httpx

# How often the loop reads the record, in seconds. A guess: a minute late on an hour is nothing,
# and a step reads one small file.
EVERY = 60.0
# The time between two asks. A guess of the owner's ask ("at most once an hour").
HOUR = timedelta(hours=1)
NAME = "the look at Lem's releases"


def due(look: release_record.Look | None, now: datetime) -> bool:
    """Whether the look asks at `now`: with no record, or an `asked` an hour old or more; an
    `asked` later than `now`, after the clock went back, asks too."""
    return look is None or not look.asked <= now < look.asked + HOUR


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
    package, the transport of its requests (a stand-in one in a test) and its clock."""

    home: Path
    environ: Mapping[str, str]
    package: Path = paths.PACKAGE
    transport: httpx.BaseTransport | None = None
    now: Callable[[], datetime] = clock.now

    def step(self) -> None:
        """One step: ask when the look is due here; a failed ask is one line in the log."""
        if release_record.quiet(self.home, self.environ, self.package):
            return
        moment = self.now()
        if not due(release_record.read(self.home), moment):
            return
        facts = installs.read(self.environ)
        try:
            release_record.looked(self.home, facts, moment, self.transport)
        except github_releases.Unanswered as error:
            say(f"{NAME} got no answer, and the board keeps the last one: {error}")


def turn(home: Path) -> Turn:
    """The look as a loop of the server's life: a step every EVERY seconds."""
    looker = Looker(home=home, environ=os.environ)
    return Turn(name=NAME, every=EVERY, step=looker.step)
