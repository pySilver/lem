"""Whether a task went alone, for the plan's message in the task's Inbox thread (`alone_plan.py`;
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 5).

A task went alone when it goes alone now by his word or his "busy" (`model/owner/alone.py`
`takes_options`; a night's task keeps its own message), when Lem took an option for him, or when
his "go alone" wrote the owner's merge mark (`model/task/merge_mark.py`). The picks and the mark
stay on record after his "with me", so the message still names them.
"""

from typing import TYPE_CHECKING

from lem.model.decisions import marks
from lem.model.owner import alone
from lem.model.task import merge_mark
from lem.records.decisions import Taken

if TYPE_CHECKING:
    from lem.records.busy import Busy
    from lem.records.decisions import Decision
    from lem.records.task import Task

LEM = "lem"
# The owner's merge mark that his "go alone" writes: by him, its what and its why.
GO_ALONE_MARK = ("owner", marks.REVIEW, merge_mark.GO_ALONE)


def gone(one: Decision) -> bool:
    """Whether the decision `one` shows that the task went alone: an option Lem took for the
    owner, or the merge mark that his "go alone" wrote."""
    if not isinstance(one, Taken):
        return False
    said = (one.by, one.what, one.why)
    return one.by == LEM or said == GO_ALONE_MARK


def went_alone(task: Task, busy: Busy | None) -> bool:
    """Whether the task `task` went alone, with his word `busy` on the machine."""
    return alone.takes_options(task, busy) or any(map(gone, task.decisions))
