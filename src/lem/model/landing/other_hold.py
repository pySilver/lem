"""The way on of a task's hold that comes before the stop after review rounds that keep leaving a
must-fix (`model/landing/review_stop.py`): `lem land stop` puts no hold over another one, so the
landing waits on that hold's own way on, in its own words where it has them, and never names
`lem land stop`, which would refuse it."""

from typing import TYPE_CHECKING

from lem.records.holds import Blocked, Parked

if TYPE_CHECKING:
    from lem.records.task import Task

FIRST = "after another hold of the task:"


def after(task: Task) -> str:
    """The wait on the hold of the task `task`, which is not the stop's, with its way on."""
    hold, slug = task.hold, task.slug
    if isinstance(hold, Blocked):
        return f"{FIRST} {hold.why}; {hold.fix}"
    if isinstance(hold, Parked):
        return f"{FIRST} the owner parked it: lem task resume {slug} brings it back on his word"
    return f"{FIRST} lem waiting names the way on of {slug}'s hold"
