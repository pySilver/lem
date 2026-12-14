"""The look at Lem's releases on GitHub and its record, `release-look.json` in Lem's home folder:
the board server's look of the hour (`board/release_look.py`) and the start of `lem update` ask
through `looked` (`docs/plans/2026-12-13-board-offers-the-new-release-with-its-changelog.md`,
criteria 9 and 10).

An answer writes `asked`, `answered` and its releases; a failed ask writes `asked` and keeps
`answered` and the releases, so the notice of the last answer stays and no page shows an error.
No ask and no record on a Mac that runs `main`, or in a run from a clone of Lem's source: Lem asks
only as an installed app, by the rule of `lem version`'s `runs` (`cli/version.py`).
"""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.adapters import github_releases
from lem.hooks import switch
from lem.kernel import files, paths
from lem.model.update.news import Installs, Release, oldest
from lem.records.base import Moment

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime
    from pathlib import Path

    import httpx

RECORD = "release-look.json"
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
