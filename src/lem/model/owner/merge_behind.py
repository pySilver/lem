"""Whether the authority of a task (the owner's approval, or the merge agent's read that says
merge) waits in the merge line behind another task that holds its front
(`model/landing/merge_front.py`): the board's merge wait reads it for `front`
(`merging.merge_wait`)."""

from typing import TYPE_CHECKING

from lem.model.landing import merge_front, merge_recheck
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.owner.looks import Look
    from lem.records.landing.propose import MergeRead


def behind(look: Look, counted: Callable[[Look], MergeRead | None]) -> bool:
    """Whether the authority of this task waits in the merge line behind another task that
    holds its front, with nothing for its session to do meanwhile: its base moved,
    so its run waits for the front, or a read of the merge agent counts for its tip on the
    base as it is (`counted`, `merging.counted`: it covers that base, or is kept there). A
    tip that no read counts for waits for the merge agent's read first."""
    holder = look.basis.front
    record = look.record
    if holder in {None, record.task.slug}:
        return False
    if not merge_front.waits(record, land=look.basis.land):
        return False
    landing = record.landing or Landing()
    base = look.basis.base
    moved = bool(base and merge_recheck.moved(landing, base))
    return moved or counted(look) is not None
