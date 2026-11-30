"""Whether the owner's approval of a task waits in the merge line behind another task that holds
its front (`model/landing/merge_front.py`): the board's merge wait reads it for `front`
(`merging.merge_wait`), and the merge's confirm step for where his merge that stands goes
(`board/views/panel/merge_said.py`)."""

from typing import TYPE_CHECKING

from lem.model.landing import merge_front, merge_recheck, mergeread
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.owner.looks import Look


def behind(look: Look) -> bool:
    """Whether the owner's approval of this task waits in the merge line behind another
    task that holds its front, with nothing for its session to do meanwhile: its base moved,
    so its run waits for the front, or a read of the merge agent covers its tip. A tip that
    no read covers on the base as it is waits for the merge agent's read first."""
    holder = look.basis.front
    record = look.record
    if holder in {None, record.task.slug} or not merge_front.waits(record):
        return False
    landing = record.landing or Landing()
    base = look.basis.base
    moved = bool(base and merge_recheck.moved(landing, base))
    return moved or mergeread.latest(landing, look.basis.tree) is not None
