"""When a task first went alone, at any time of its life: the line of the pull request's head
"It ran without the owner from ..." reads it (`app/landing/pr_head.py`;
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criteria 3, 6 and 8), for a task that
did not run without him from its start (`way.from_start`), which has the line "Autonomous: ..."
in its place (`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 2).

A task goes alone by its key, by his "go alone" or "busy" of Lem 0.4.26, or as a night's task,
and a "with me" or a "back" of that release brought it back to him; each going alone leaves a
fact on record that nothing clears: the owner's merge mark it wrote (by the owner, "who merges
the task", why "go alone" or "busy since ...", `merge_mark.py`), each option Lem 0.4.26 took for
him because the task went alone (by Lem, why "the task goes alone", `PICKED`), and the task's own
word while it still stands (`mode_since`, or the open of a night's task). The earliest of them
is the moment the task first went alone; a task with none of them never did.
"""

from typing import TYPE_CHECKING

from lem.model.decisions import marks
from lem.model.task import merge_mark
from lem.records.decisions import Taken

if TYPE_CHECKING:
    from collections.abc import Iterator
    from datetime import datetime

    from lem.records.task import Task

# The start of the why of each option Lem 0.4.26 or 0.4.27 took for the owner as the task went
# alone, which a record of those releases may hold; 0.4.29 or later may drop it.
PICKED = "the task goes alone"


def marked(one: Taken) -> bool:
    """Whether the decision `one` is the owner's merge mark that a going alone wrote."""
    return (
        one.by == "owner"
        and one.what == marks.REVIEW
        and merge_mark.went_alone(one.why)
    )


def picked(one: Taken) -> bool:
    """Whether the decision `one` is an option Lem took for the owner as the task went alone."""
    return one.by == "lem" and one.why.startswith(PICKED)


def moments(task: Task) -> Iterator[datetime]:
    """Each moment on record at which the task went alone."""
    for one in task.decisions:
        if isinstance(one, Taken) and (marked(one) or picked(one)):
            yield one.at
    if task.mode == "alone":
        yield task.mode_since or task.opened


def since(task: Task) -> datetime | None:
    """The moment the task first went alone; None when it never did."""
    return min(moments(task), default=None)
