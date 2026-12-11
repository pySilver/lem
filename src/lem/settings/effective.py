"""The settings in force: each key from the nearest file that holds it, else Lem's default,
with the name of that file as the key's `from`.

The four files are read nearest first (`places.NEAREST`), so a key of the local file wins over
the team's, the team's over the developer's home file, and a table only one file may hold comes
from that file. A list (`seats.experts`) is one value and is replaced whole. A table with no
fixed keys (`[peers]`, `[built]`) has no key with a value when no file names one. `branch.land`
is the one key that joins by another rule (`land.owner_said`).
"""

from typing import TYPE_CHECKING, Annotated

import msgspec

from lem.settings import land, places
from lem.settings.machine import Corrections, Handoff, Host, Load, Port, Serve
from lem.settings.personal import AutoPick
from lem.settings.shared import Ask, Naps, Seats, State
from lem.settings.table import Table
from lem.settings.team import Branch, Built, Checks, Flow, Jev, Paths, Tracker

if TYPE_CHECKING:
    from collections.abc import Sequence

type Tables = dict[str, object]
type Named = tuple[Tables, str]


class InForce(Branch, frozen=True, kw_only=True):
    """`[branch]` in force: the team's keys, and `explainer`, which only the developer's own
    files may say, and only as false (`personal.OwnBranch`). It loads for one release, and
    nothing but `lem doctor`'s row of it reads it (`cli/doctor/old_settings.py`)."""

    explainer: Annotated[
        bool,
        msgspec.Meta(
            description=(
                "branch.explainer: ignored; every approval and every pull request gets its "
                "explainer page"
            )
        ),
    ] = True


class Effective(Table, frozen=True, kw_only=True):
    """Every table, as it is in force for one checkout on this machine."""

    paths: Paths = Paths()
    branch: InForce = InForce()
    checks: Checks = Checks()
    flow: Flow = Flow()
    seats: Seats = Seats()
    tracker: Tracker | None = None
    naps: Naps = Naps()
    state: State = State()
    jev: Jev = Jev()
    built: Built = msgspec.field(default_factory=dict)
    # Read by nothing, so that a home file that holds them loads; 0.4.29 or later may drop them.
    ask: Ask = Ask()
    auto_pick: AutoPick = AutoPick()
    load: Load = Load()
    serve: Serve = Serve()
    peers: dict[Host, Port] = msgspec.field(default_factory=dict)
    # Read by nothing, so that a machine's file that holds it loads; 0.4.29 or later may drop it.
    handoff: Handoff = Handoff()
    corrections: Corrections = Corrections()


def merged(files: Sequence[Named]) -> Tables:
    """The tables of `files`, nearest first, each key from the first file that holds it, and
    `branch.land` "owner" when any file says it (`land.owner_said`)."""
    found: dict[str, dict[str, object]] = {}
    for tables, _ in reversed(files):
        for table, body in tables.items():
            if isinstance(body, dict):
                found.setdefault(table, {}).update(body)
    if land.owner_said(files) is not None:
        found["branch"]["land"] = land.OWNER
    return dict(found)


def keys() -> tuple[str, ...]:
    """Every `table.key` of the settings that has a value with no file, in their order."""
    tables = msgspec.structs.fields(Effective)
    shapes = (field for field in tables if isinstance(field.type, type))
    return tuple(
        f"{shape.name}.{key.name}"
        for shape in shapes
        if shape.name != "tracker"
        for key in msgspec.structs.fields(shape.type)
    )


def held(tables: Tables, name: str) -> dict[str, str]:
    """Each `table.key` one file holds, and the file's name."""
    found: dict[str, str] = {}
    for table, body in tables.items():
        keys_held = body if isinstance(body, dict) else {}
        dotted = (f"{table}.{key}" for key in keys_held)
        found.update(dict.fromkeys(dotted, name))
    return found


def sources(files: Sequence[Named]) -> dict[str, str]:
    """Each `table.key` in force and the name of the file it comes from, or Lem's default;
    `branch.land` from the nearest file that says "owner", when one does (`land.owner_said`)."""
    found = dict.fromkeys(keys(), places.DEFAULT)
    for tables, name in reversed(files):
        found.update(held(tables, name))
    said = land.owner_said(files)
    if said is not None:
        found["branch.land"] = said
    return found
