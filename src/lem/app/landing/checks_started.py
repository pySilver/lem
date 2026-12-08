"""The last start of a landing on this machine, the file `load.last` of Lem's home, which the
spacing of the landings' starts reads (`model/landing/checks_spacing.py`).

The start of a landing's checks, a sync's checks or the polish pass's check writes it whole,
under the hold of `load.lock`, also when the machine counts no places; each look of a landing
reads it under the same hold. A test run neither writes it nor reads it. The release before
reads no such file.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.model.landing.checks_spacing import LastStart

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing import checks_line

LAST = "load.last"


def last_of(home: Path) -> LastStart | None:
    """The last start of a landing, under the hold of `load.lock`; None before the first."""
    try:
        body = (home / LAST).read_bytes()
    except FileNotFoundError:
        return None
    return msgspec.json.decode(body, type=LastStart)


def gap_of(home: Path, now: float) -> checks_line.Look | None:
    """The wait of a landing that would start at `now`, less than a minute after the last
    start; None when none started in that minute."""
    last = last_of(home)
    return None if last is None else last.gap(now)


def wrote(home: Path, last: LastStart) -> None:
    """Write the start of a landing whole, under the hold of `load.lock`."""
    files.write_whole(home / LAST, msgspec.json.encode(last))
