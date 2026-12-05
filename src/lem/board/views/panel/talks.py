"""Whether a task is a talk now, as the board's line of where the owner answers reads it
(`ways.asked_way`; criterion 1 of `docs/plans/2026-12-05-one-question-one-place.md`): his answer
awaited on its request, its order, its interview or its criteria, while the task goes alone by
no cause and takes no night's path (`model/owner/alone.py`). A talk's question has one place, the
task's session."""

from typing import TYPE_CHECKING

from lem.model.owner import alone
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.board.views.world import Seen

# The owner's waits of a talk.
TALK = frozenset(("request", "order", "interview", "criteria"))


def talking(seen: Seen) -> bool:
    """Whether the task of `seen` is a talk now, with the owner's word on the machine."""
    task = seen.record.task
    hold = task.hold
    if not isinstance(hold, OwnerHold) or hold.on not in TALK:
        return False
    if alone.night_path(task):
        return False
    return not alone.alone(task, seen.busy).alone
