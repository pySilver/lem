"""The line of what the backlog holds (`board_pages.backlog_page` on `main`): `2 items in
docs/backlog · 1 kept in a review · read 16:00`, the second part only when the owner's Keep
wrote an item that is there, with how many items cannot be read when some cannot. It counts the
items that are still work, as the Backlog key does (`counts.py`)."""

from typing import TYPE_CHECKING

from lem.board.inputs.clock import stamp
from lem.board.inputs.names import plural
from lem.board.views.backlog import counts

if TYPE_CHECKING:
    from lem.board.views.backlog_read import Shelved
    from lem.board.views.world import World


def summary_of(world: World) -> str:
    """The line of what the world's backlog holds; empty with no read."""
    shelved = world.backlog
    if shelved is None:
        return ""
    clock = world.clock
    read = stamp(shelved.read, clock.now, clock.zone)
    said = (holding(shelved), kept_said(shelved), broken_said(shelved))
    parts = (*said, f"read {read}")
    return " · ".join(part for part in parts if part)


def holding(shelved: Shelved) -> str:
    """How many items of the backlog folder count as work."""
    inside = f"{shelved.folder}/"
    found = counts.work_entries(shelved)
    mine = sum(1 for entry in found if entry.path.startswith(inside))
    return f"{plural(mine, 'item')} in {shelved.folder}"


def kept_said(shelved: Shelved) -> str:
    """How many items the owner's Keep wrote count as work; empty when none does."""
    named = set(shelved.kept)
    found = counts.work_entries(shelved)
    kept = sum(1 for entry in found if entry.path in named)
    return f"{kept} kept in a review" if kept else ""


def broken_said(shelved: Shelved) -> str:
    """How many items cannot be read; empty when every item reads."""
    broken = sum(1 for entry in shelved.entries if entry.bad is not None)
    return f"{broken} cannot be read" if broken else ""
