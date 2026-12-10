"""The row of this machine's settings: the gate of the counted test runs (their places and the
load number).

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

LOAD_LINE = "lem settings set load.start N --machine"
LOAD_USED_FOR = (
    "a counted test run (a landing's checks, the polish pass's check of the criteria, a sync's "
    "checks, `lem fence`, `lem serial`) starts only in a free place of its kind (load.slots "
    "landings, and as many test runs) and while its load average is below the number set for "
    "this machine"
)


def settled(look: Look) -> Loaded:
    """The machine's settings in force; refused when a file does not read."""
    return settings_of(None, look.environ)


def machine_file(look: Look) -> str:
    """The machine's own settings file, as a person writes it."""
    path = paths.home(look.environ) / places.MACHINE
    return places.shown(path, look.environ)


def load_now() -> str:
    """The load average now, and the cores."""
    load = round(os.getloadavg()[0], 1)
    cores = os.cpu_count()
    return f"{load:g} now, on {cores} cores"


def gate_said(look: Look, loaded: Loaded) -> tuple[str, str | None]:
    """What the gate is now, and what happens without one."""
    start = loaded.settings.load.start
    now = load_now()
    where = machine_file(look)
    if not start:
        return (
            (
                f"no gate on this machine (load.start = 0); the load average is {now}; "
                f"{places_said(loaded)}"
            ),
            (
                f"a counted test run waits for no load, only for a free place. "
                f"`{LOAD_LINE}` sets a number in {where}, for every repository on this "
                "machine"
            ),
        )
    whose = ", Lem's default" if loaded.sources["load.start"] == places.DEFAULT else ""
    said = f"the checks start below a load average of {start:g}{whose}; it is {now} ({where})"
    return f"{said}; {places_said(loaded)}", None


def places_said(loaded: Loaded) -> str:
    """How many landings, and as many test runs again, go at one time on this machine."""
    slots = loaded.settings.load.slots
    if not slots:
        return "no count of the test runs (load.slots = 0)"
    return (
        f"{slots} landings and {slots} test runs at one time (load.slots, a place each)"
    )


def load_row(look: Look) -> Row:
    """The load average under which the checks of a landing start on this machine."""
    loaded = settled(look)
    detail, without = gate_said(look, loaded)
    return Row(
        name="load gate",
        need=OPTIONAL,
        found=bool(loaded.settings.load.start),
        detail=detail,
        used_for=LOAD_USED_FOR,
        without_it=without,
        line=LOAD_LINE,
    )
