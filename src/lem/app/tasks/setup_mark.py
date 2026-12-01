"""The setup that waits on a task's record (`Landing.setup_due`), written by an act that is no
step of the task's own landing. A feature's worktree takes in commits by two such acts: its sync
merges origin's base and fast-forwards to origin's feature branch, and a part's `lem land
merged` fast-forwards it to the part's merge. Each writes the setup that waits on the feature's
record before it moves the worktree, so that a stop between the move and the setup leaves it due:
the next sync runs it (`sync_setup.py`), and so does the feature's `lem land base`
(`app/landing/base_setup.py`), which a setup that waits keeps due. Only a setup that passed
clears it.

Each write takes the task's own lock and the record as it is then, as a part's join does
(`feature.py`), so that it makes no other write of the record stale and loses none. The value is
the commit the worktree had before the move, the commit whose setup it has, a `Sha` as Lem 0.4.5
reads the key.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.tasks import where
from lem.kernel import locks, release
from lem.model.landing import setup_due
from lem.store import guard, places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Sha
    from lem.records.record import Record


def waiting(workspace: places.Workspace, slug: str) -> bool:
    """Whether a setup waits on the task's record now."""
    landing = tasks.read(workspace.state, slug).landing
    return landing is not None and landing.setup_due is not None


def written(workspace: places.Workspace, slug: str, before: Sha | None) -> None:
    """Write `before` as the setup that waits, or None once a setup passed, under the task's
    lock; a setup that waits already keeps its commit, and a record with nothing to change is
    not written."""
    state = workspace.state
    guard.writable(state)
    folder = places.task_folder(state, slug)
    with locks.held(folder / tasks.LOCK):
        record = tasks.read(state, slug)
        now = record.landing.setup_due if record.landing else None
        if (now is None) == (before is None):
            return
        tasks.writable(record, release.running())
        tasks.update_held(folder, record, partial(setup_due.waits, fork=before))


def marked(workspace: places.Workspace, slug: str, before: Sha) -> None:
    """Before an act moves the task's worktree from `before`: a setup waits."""
    written(workspace, slug, before)


def cleared(workspace: places.Workspace, slug: str) -> None:
    """After a setup passed in the task's worktree: no setup waits."""
    written(workspace, slug, None)


def part_moves(
    workspace: places.Workspace, part: Record, checkout: Path, before: Sha
) -> None:
    """Before a part's `lem land merged` fast-forwards `checkout` from `before`: a setup waits
    for the part's feature, when `checkout` is the feature's worktree."""
    feature = part.task.part_of
    if feature is None:
        return
    if checkout.resolve() != where.worktree(workspace, feature).resolve():
        return
    marked(workspace, feature, before)
