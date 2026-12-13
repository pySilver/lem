"""The row of this machine's settings: the count of places of the counted test runs, which with
a run's turn alone decides when it starts; the load decides no start, and the row names none.

The values are the settings in force (`settings.load.settings_of`); a file that does not read is
the row's detail, with what stops until it reads.
"""

import os
from typing import TYPE_CHECKING

from lem.cli.doctor.row import OPTIONAL, Row
from lem.kernel import paths
from lem.settings import places
from lem.settings.load import settings_of

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look
    from lem.settings.load import Loaded

NAME = "places of the test runs"
PLACES_LINE = "lem settings set load.slots N --machine"
PLACES_USED_FOR = (
    "a counted test run (a landing's checks, the polish pass's check of the criteria when they "
    "name a test, a sync's checks, `lem fence`, `lem serial`, `lem criteria red`) starts by its "
    "turn in the line, in a free place of its kind: load.slots landings, and as many test runs "
    "again"
)


def settled(look: Look) -> Loaded:
    """The machine's settings in force; refused when a file does not read."""
    return settings_of(None, look.environ)


def machine_file(look: Look) -> str:
    """The machine's own settings file, as a person writes it."""
    path = paths.home(look.environ) / places.MACHINE
    return places.shown(path, look.environ)


def places_said(look: Look, loaded: Loaded) -> tuple[str, str | None]:
    """How many landings, and as many test runs again, go at one time on this machine, and
    what happens with no count."""
    slots = loaded.settings.load.slots
    cores = f"this machine has {os.cpu_count()} cores"
    where = machine_file(look)
    if not slots:
        return (
            f"no count of the test runs (load.slots = 0, {where}); {cores}",
            (
                "every counted test run starts at once, beside all the others. "
                f"`{PLACES_LINE}` sets a count in {where}, for every repository on this "
                "machine"
            ),
        )
    whose = "Lem's default" if loaded.sources["load.slots"] == places.DEFAULT else where
    return f"{counted(slots)} at one time (load.slots, {whose}); {cores}", None


def counted(slots: int) -> str:
    """`slots` landings and as many test runs, in words."""
    if slots == 1:
        return "1 landing and 1 test run"
    return f"{slots} landings and {slots} test runs"


def places_row(look: Look) -> Row:
    """How many counted test runs of each kind go at one time on this machine."""
    loaded = settled(look)
    detail, without = places_said(look, loaded)
    return Row(
        name=NAME,
        need=OPTIONAL,
        found=bool(loaded.settings.load.slots),
        detail=detail,
        used_for=PLACES_USED_FOR,
        without_it=without,
        line=PLACES_LINE,
    )
