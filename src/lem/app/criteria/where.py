"""Where a task's criteria are: the workspace of the call, the task's folder, its `criteria.md`,
its worktree, and its plan in the worktree.

The plan is in the settings' `paths.plans` of the task's worktree, named as `paths.plan_file`
says (`docs/plans/YYYY-MM-DD-SLUG.md` by default), the newest day's when there are several, or,
for a task resumed from a dropped one, the plan of the nearest task it came from that has one,
which its branch holds until its lead writes one of its own (`plans.found` on `main`). A feature
in parts has its end's plan only, named apart (`app/tasks/plans.py`, `named_as`), never the plan
of the whole its branch holds.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.tasks import plans as plan_names
from lem.app.tasks import release, where
from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.model.task import plans
from lem.settings.load import settings_of
from lem.store import places, tasks

if TYPE_CHECKING:
    from contextlib import AbstractContextManager
    from io import TextIOWrapper
    from pathlib import Path

    from lem.records.record import Record

NAME = "criteria.md"
LOCK = "criteria.lock"


@dataclass(frozen=True, kw_only=True, slots=True)
class Here:
    """A task's places: the workspace, the task's folder, and its worktree."""

    workspace: places.Workspace
    slug: str

    @property
    def folder(self) -> Path:
        """The task's folder in the state."""
        return places.task_folder(self.workspace.state, self.slug)

    @property
    def sheet(self) -> Path:
        """`criteria.md` in the task's folder: the interview's criteria, or the fast track's
        one criterion."""
        return self.folder / NAME

    @property
    def worktree(self) -> Path:
        """The task's worktree, which nothing here makes."""
        return self.workspace.lem / where.WORKTREES / self.slug

    def held(self) -> AbstractContextManager[TextIOWrapper]:
        """The task's criteria lock, which a change of its criteria and an approval of them
        hold over their write of the record and of `criteria.md` (`criteria.lock` on
        `main`): of two at one time, one ends before the other reads."""
        return locks.held(self.folder / LOCK)

    def read(self) -> Record:
        """The task's record."""
        return tasks.read(self.workspace.state, self.slug)


def here_of(folder: Path, slug: str) -> Here:
    """The places of the task `slug` of the workspace `folder` is in."""
    workspace = places.workspace(folder)
    places.task_folder(workspace.state, slug)
    return Here(workspace=workspace, slug=slug)


def acting_of(folder: Path, slug: str) -> Here:
    """The places of the task `slug`, for a command that writes its record; refused when the
    task's record does not read (`app/tasks/release.py`). A command that only shows takes
    `here_of`."""
    here = here_of(folder, slug)
    release.checked(here.workspace.state, slug)
    return here


def own_plan(folder: Path, slug: str, pattern: str) -> Path | None:
    """The plan of `slug` in the plans folder, named as `pattern` says, the newest day's;
    None when it has none."""
    if not folder.is_dir():
        return None
    listed = (path.name for path in folder.iterdir())
    named = plans.newest(listed, pattern, (slug,))
    return folder / named if named else None


def plan_of(here: Here, record: Record) -> Path | None:
    """The task's plan in its worktree, or the plan of the nearest task it came from that has
    one, or, for a feature in parts, its end's plan; None when there is none."""
    paths = settings_of(here.workspace.checkout).settings.paths
    folder = here.worktree / paths.plans
    chain = [record.task.slug]
    came = record.task.resumed_from
    while came is not None and came not in chain:
        chain.append(came)
        came = tasks.read(here.workspace.state, came).task.resumed_from
    found = (
        own_plan(folder, slug, paths.plan_file)
        for slug in plan_names.named_as(here.workspace.state, record, chain)
    )
    return next((plan for plan in found if plan is not None), None)


def worktree_of(here: Here) -> Path:
    """The task's worktree; refused before it has one."""
    worktree = here.worktree
    if not (worktree / ".git").exists():
        raise Refusal(
            "no-worktree",
            f"{here.slug} has no worktree at {worktree}",
            f"lem task worktree {here.slug} makes it",
        )
    return worktree
