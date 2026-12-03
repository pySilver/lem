"""The read that counts on origin's base as the landing sees it now (`kept_read.py`): the read
that covers that base, else the read kept there (`merge.kept`). The gap step and the owner's
word beside a gap's builder read it."""

from typing import TYPE_CHECKING

from lem.model.landing import merge, mergeread
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.propose import MergeRead
    from lem.records.record import Record


def counted(record: Record, world: World) -> MergeRead | None:
    """The read that counts on origin's base as it is now: the read that covers it, else the
    read kept there."""
    landing = record.landing or Landing()
    return mergeread.latest(landing, world.base_tree) or merge.kept(record, world)
