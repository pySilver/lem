"""Set a red-base hold under the workspace lock and the task's step lock.

The read of the repair and the write that names it hold the workspace lock (`store/workspace.py`),
which the hourly prune holds over its last check of what a live step needs and the rename of an
ended task's folder: the prune sees the hold wait for the repair, or the hold is refused with no
task. The workspace lock comes first, then the step lock, then the task's lock of `tasks.update`.
"""

from typing import TYPE_CHECKING

from lem.app.tasks import release
from lem.kernel import clock
from lem.model.task import red_base
from lem.store import places, steps, tasks, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.task import Task

# The step's name on the task's step lock, which names its command.
STEP = "task red-base"


def run(folder: Path, slug: str, after: str) -> Task:
    """The task with its hold set."""
    state = places.workspace(folder).state
    tasks.read(state, slug)
    now = clock.now()
    with workspace.held(state), steps.step(state, slug, STEP, now):
        record = release.checked(state, slug)
        updated = red_base.blocked(record, tasks.read(state, after), now)
        if updated is record:
            return record.task
        return tasks.update(state, slug, lambda _: updated, record.revision).task
