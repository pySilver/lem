"""The board server's look at Lem's releases on GitHub, at most once an hour, and the record of
its last answer, `release-look.json` in Lem's home folder (`docs/plans/2026-12-13-board-offers-
the-new-release-with-its-changelog.md`, task 1; criteria 1, 9 and 10).

A loop of the server's life steps every EVERY seconds and asks GitHub only when the record's
`asked` is an hour old or more, or there is no record: the hour counts from the last ask, success
or failure, across restarts of the server, so a restart neither asks again within the hour nor
waits a second hour (`turns.kept_up` waits a whole period before each step, which an hourly
period would add to the hour). The ask runs in the loop's worker thread, never in a page's
request. An answer writes `asked`, `answered` and its releases; a failed ask writes `asked`, one
line in the server's log, and keeps `answered` and the releases, so the notice of the last answer
stays and no page shows an error. `lem update` asks at its start through `looked` too.

No ask and no record on a Mac that runs `main`, or in a run from a clone of Lem's source: Lem asks
only as an installed app, by the rule of `lem version`'s `runs` (`cli/version.py`).
"""

import os
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.adapters import github_releases
from lem.app.update import installs
from lem.board.handover import say
from lem.board.turns import Turn
from lem.hooks import switch
from lem.kernel import clock, files, paths
from lem.model.update.news import Installs, News, Release, news, oldest
from lem.records.base import Moment

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from datetime import datetime
    from pathlib import Path

    import httpx

RECORD = "release-look.json"
# How often the loop reads the record, in seconds. A guess: a minute late on an hour is nothing,
# and a step reads one small file.
EVERY = 60.0
# The time between two asks. A guess of the owner's ask ("at most once an hour").
HOUR = timedelta(hours=1)
NAME = "the look at Lem's releases"
# The folder only an installed app's package holds (`cli/version.py`, `runs`).
INSTALLED = "data"


class Look(msgspec.Struct, frozen=True, kw_only=True, omit_defaults=True):
    """The record of the look: when it last asked, when GitHub last answered, and the releases
    of that answer, newest first."""

    asked: Moment
    answered: Moment | None = None
    releases: tuple[Release, ...] = ()


def read(home: Path) -> Look | None:
    """The record in Lem's home folder `home`; None when there is none or it does not read."""
    try:
        return msgspec.json.decode((home / RECORD).read_bytes(), type=Look)
    except OSError, msgspec.DecodeError:
        return None


def written(home: Path, look: Look) -> None:
    """Write the record `look` whole in Lem's home folder `home`."""
    files.write_whole(home / RECORD, msgspec.json.encode(look))


def due(look: Look | None, now: datetime) -> bool:
    """Whether the look asks at `now`: with no record, or an `asked` an hour old or more; an
    `asked` later than `now`, after the clock went back, asks too."""
    return look is None or not look.asked <= now < look.asked + HOUR


def quiet(
    home: Path, environ: Mapping[str, str], package: Path = paths.PACKAGE
) -> bool:
    """Whether Lem asks GitHub nothing here: the switch of `home` says `main`, the package
    `package` is a build of `main`, or it is no installed app's (a clone of Lem's source)."""
    if switch.runs(str(home)) == switch.MAIN:
        return True
    if switch.package_build(str(package), environ) is not None:
        return True
    return not (package / INSTALLED).is_dir()


def looked(
    home: Path,
    facts: Installs,
    now: datetime,
    transport: httpx.BaseTransport | None = None,
) -> Look:
    """Ask GitHub at `now` for the releases down to the oldest install of `facts`, and write
    the record; on no answer, write `asked` with the last answer kept, and raise
    `github_releases.Unanswered`."""
    try:
        releases = github_releases.listed(oldest(facts), transport)
    except github_releases.Unanswered:
        kept = read(home) or Look(asked=now)
        written(home, replace(kept, asked=now))
        raise
    look = Look(asked=now, answered=now, releases=releases)
    written(home, look)
    return look


def news_of(
    home: Path,
    environ: Mapping[str, str],
    facts: Installs,
    package: Path = paths.PACKAGE,
) -> News | None:
    """The newer release for this Mac by the rule of `model/update/news.py`, over the record's
    last answer and the installs `facts`; None with no record, or where Lem asks nothing."""
    look = None if quiet(home, environ, package) else read(home)
    return None if look is None else news(look.releases, facts)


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
        if quiet(self.home, self.environ, self.package):
            return
        moment = self.now()
        if not due(read(self.home), moment):
            return
        try:
            looked(self.home, installs.read(self.environ), moment, self.transport)
        except github_releases.Unanswered as error:
            say(f"{NAME} got no answer, and the board keeps the last one: {error}")


def turn(home: Path) -> Turn:
    """The look as a loop of the server's life: a step every EVERY seconds."""
    looker = Looker(home=home, environ=os.environ)
    return Turn(name=NAME, every=EVERY, step=looker.step)
