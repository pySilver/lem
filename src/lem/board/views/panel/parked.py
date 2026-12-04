"""The card of a parked task above its large card (`board_task.parked_card` on `main`): since
when, and why in the owner's words."""

from typing import TYPE_CHECKING

from lem.board.inputs.task.overview import Put
from lem.board.views.panel.common import stamp
from lem.board.views.panel.facts import parked_why
from lem.records.holds import Parked

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World


def parked(world: World, seen: Seen) -> Put | None:
    """A parked task's first line: since when, and why in the owner's words."""
    task = seen.record.task
    hold = task.hold
    if not isinstance(hold, Parked):
        return None
    return Put(
        since=stamp(world, hold.since),
        why=parked_why(seen),
    )
