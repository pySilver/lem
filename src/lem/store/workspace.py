"""The workspace lock, over a claim: the scan of every task's record and the publication of
the new task's record, together (the design's part 3, "Locks"); and over the writes that name
another task as one a task waits for (`lem task read` with `--after`, a red-base hold), so that
the hourly prune's last check of what a live step needs sees them or finds the named task gone.

The workspace lock comes before a task's lock: a step takes it, then a task's `task.lock`
(`tasks.update`, `tasks.update_held`) or `step.lock` (`steps.step`), and nothing takes it while
it holds a task's lock. `claimed` holds it, then `tasks.create` takes the new task's lock.

The rule of a claim (a ticket held by a landed task, an item held by an open task) is the
caller's pure function: it reads every record and gives the new one, or refuses.
"""

from collections.abc import Callable
from contextlib import contextmanager
from typing import TYPE_CHECKING

from lem.kernel import locks
from lem.store import guard, places, reviewer_items, tasks

if TYPE_CHECKING:
    from collections.abc import Generator
    from pathlib import Path

    from lem.records.record import Record

LOCK = "workspace.lock"

type Claim = Callable[[tuple[Record, ...]], Record]


@contextmanager
def held(state: Path) -> Generator[None]:
    """Hold the workspace lock of `state`, waiting for another holder; its caller holds no
    task's lock."""
    with locks.held(places.locks_folder(state) / LOCK):
        yield


def claimed(state: Path, claim: Claim) -> Record:
    """Under the workspace lock, give `claim` every record and create the record it gives."""
    guard.writable(state)
    with held(state):
        return published(state, claim(tasks.every(state)))


def published(state: Path, record: Record) -> Record:
    """Check the reviewer item and publish its claim together, inside the workspace lock."""
    checkout = state.parent.parent
    path = reviewer_items.relative(checkout, record.task.backlog_item or "")
    if path is None:
        return tasks.create(state, record)
    with reviewer_items.held(state):
        reviewer_items.require(checkout, path)
        return tasks.create(state, record)
