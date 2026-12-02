"""The owner's rule of a pick by time and the moment of his last message, as Lem's home folder
holds them: `[auto_pick]` of his `settings.toml` (`settings/personal.py`), read and checked, and
the time of change of the file `heard`, which the prompt hook touches on each message of his on
this Mac (`hooks/heard.py`). With no such file no message of his is on record, which a pick
by time reads as unknown.
"""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.hooks import heard
from lem.model.owner.pick import Rule
from lem.settings import files, places, reading
from lem.settings.personal import Home

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.model.owner.looks import Look


def rule(home: Path, environ: Mapping[str, str]) -> Rule:
    """The rule his home file sets; the rule that takes nothing while `auto_pick.on` is not
    true. A file that does not read is refused, as for every command that reads it."""
    where = reading.Where(checkout=None, home=home, environ=environ)
    tables, name = reading.read(where, (places.Scope.home,))[0]
    found = files.converted(tables, Home, name).auto_pick
    if not found.on:
        return Rule()
    return Rule(minutes=found.minutes, while_active=found.while_active)


def ruled(looks: tuple[Look, ...], given: Rule) -> tuple[Look, ...]:
    """Each task's look with the rule `given`, which its card rows say."""
    return tuple(replace(look, pick=given) for look in looks)


def last_heard(home: Path) -> datetime | None:
    """The moment of his last message on this Mac, or None when none is on record or the
    stamp does not read: unknown."""
    return changed(home / heard.NAME)


def written(home: Path) -> datetime | None:
    """The moment the owner's settings file of Lem's home folder `home` was last written, from
    which every card's minutes count: an edit of any key of it starts each interval again,
    which errs to the side of no pick. None when it is not there or does not read."""
    return changed(home / places.HOME)


def changed(path: Path) -> datetime | None:
    """The time of change of the file `path`, or None when it does not read."""
    try:
        moment = path.stat().st_mtime
    except OSError:
        return None
    return datetime.fromtimestamp(moment, UTC)
