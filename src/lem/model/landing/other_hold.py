"""The way on of a task's hold that comes before the stop after review rounds that keep leaving a
must-fix (`model/landing/review_stop.py`): `lem land stop` puts no hold over another one but the
owner's wait for his read of the plan (`first`), so the landing waits on that hold's own way on,
in its own words where it has them, and never names `lem land stop`, which would refuse it."""

from typing import TYPE_CHECKING

from lem.model.task import plan_read
from lem.records.holds import Blocked, Parked

if TYPE_CHECKING:
    from lem.records.task import Task

FIRST = "after another hold of the task:"


def first(task: Task, own: Blocked | None) -> bool:
    """Whether another hold of the task comes before the stop's, whose own hold on the task is
    `own` (`review_stop.waiting`): any hold but that one and the owner's wait for his read of
    the plan, whose build waits for his answer to the stop and whose drop is the stop's drop, so
    that the stop's hold takes its place."""
    if task.hold is None or own is not None:
        return False
    return not plan_read.waits(task)


def after(task: Task) -> str:
    """The wait on the hold of the task `task`, which is not the stop's, with its way on."""
    hold, slug = task.hold, task.slug
    if isinstance(hold, Blocked):
        return f"{FIRST} {hold.why}; {hold.fix}"
    if isinstance(hold, Parked):
        return f"{FIRST} the owner parked it: lem task resume {slug} brings it back on his word"
    return f"{FIRST} lem waiting names the way on of {slug}'s hold"
