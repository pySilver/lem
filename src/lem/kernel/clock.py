"""A moment of Lem: UTC, to the second, and the zone of this machine.

A record holds a `datetime`, which msgspec writes with a final `Z`. The moment is read here
once, by the command or the duty that acts, and comes into every rule as an argument. A page
that shows a moment to the owner converts it with `zone`, whose offset follows each moment's own
date, so a moment of December read in July keeps December's offset.
"""

import os
from datetime import UTC, datetime, tzinfo
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

MINUTES = "%Y-%m-%dT%H:%MZ"
# The file the C library reads for the zone when `TZ` is not set, on macOS a link into
# `/var/db/timezone/zoneinfo/`; the zone's key is the part of the link after ZONES.
LOCALTIME = Path("/etc/localtime")
ZONES = "zoneinfo/"


def now() -> datetime:
    """Now, in UTC, to the second: a record's moment carries no fraction."""
    return datetime.now(UTC).replace(microsecond=0)


def of_seconds(seconds: float) -> datetime:
    """The moment of `seconds` of the epoch, in UTC, to the second."""
    return datetime.fromtimestamp(seconds, UTC).replace(microsecond=0)


def minute(moment: datetime) -> str:
    """The minute in UTC as the board and a line for the owner show it."""
    return moment.astimezone(UTC).strftime(MINUTES)


def compact(moment: datetime) -> str:
    """`20261124T101818Z`: the moment in a name, where a colon may not stand."""
    return moment.astimezone(UTC).strftime("%Y%m%dT%H%M%SZ")


def zone() -> tzinfo:
    """The zone of this machine as the C library takes it, `TZ` first, else `/etc/localtime`,
    read at each call so that a Mac moved to another zone shows it. A `TZ` set empty, or `:`
    alone, is UTC. A zone no key or file names (a POSIX `TZ` such as `<+05>-5`) is the C
    library's offset of now, UTC with no zone at all."""
    setting = os.environ.get("TZ")
    if setting in {"", ":"}:
        return UTC
    named = _linked() if setting is None else setting.removeprefix(":")
    try:
        return _read(named)
    except OSError, ValueError, ZoneInfoNotFoundError:
        return datetime.now(UTC).astimezone().tzinfo or UTC


def _linked() -> str:
    """The zone key in the path `/etc/localtime` links to; the file's own path when it is no
    link, and the whole path it links to when that names no folder `zoneinfo`."""
    try:
        target = str(LOCALTIME.readlink())
    except OSError:
        return str(LOCALTIME)
    _, _, key = target.rpartition(ZONES)
    return key


def _read(named: str) -> tzinfo:
    """The zone of a key (`Europe/Warsaw`) or of the file at an absolute path."""
    if not named.startswith("/"):
        return ZoneInfo(named)
    with Path(named).open("rb") as tzif:
        return ZoneInfo.from_file(tzif, key=named)
