"""`lem task plan-file`: the name a task's plan takes in the plans folder, and the plan the task
has now, in its worktree (`project.cmd_plan_file` and `plans.found` on `main`).

`[paths]` of the settings in force names the plans folder and the pattern of a plan's name
(`lem.settings.load.settings_of`, which checks the pattern). Once a feature is in parts, its plan
is its end's own, named apart (`model/task/plans.py`, `end_of`): the plan of the whole that a
plan-only feature took into its split is the parts' map, and neither the end's path nor its
record.

A plan counts for a task only when the day its name holds is not before the day the task
opened, since a new task may take the slug of one the prune deleted, whose plan stays on the
base (`model/task/plans.py`). A line of resumes that ends at a task no record holds now, and has
no plan of its tasks' names that counts, takes the newest plan file the task's branch adds
against its base: the plan came with the branch under a gone slug's name
(`skills/lem/stages/park.md`).
"""

from functools import partial
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

from lem.app import task_reads
from lem.app.tasks import branch_paths, ports, release, where
from lem.kernel import clock
from lem.model.task import feature_parts
from lem.model.task import plans as names
from lem.records.base import Frozen
from lem.settings.load import settings_of
from lem.store import task_file

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
    from datetime import datetime

    from lem.ports.git import Git
    from lem.records.record import Record
    from lem.settings.team import Paths
    from lem.store.places import Workspace


class PlanFile(Frozen, frozen=True, kw_only=True):
    """The plan's name on the day, its path in the repository, and the plan the task has now
    (None before its lead writes one)."""

    slug: str
    pattern: str
    name: str
    path: str
    found: str | None = None


def folder_of(workspace: Workspace, slug: str, paths: Paths) -> Path:
    """The plans folder the task's plan is in: its worktree's when it has one, else the main
    checkout's."""
    worktree = workspace.lem / where.WORKTREES / slug
    root = worktree if worktree.is_dir() else workspace.checkout
    return root / paths.plans


def found(workspace: Workspace, record: Record, slugs: Iterable[str]) -> str | None:
    """The task's plan as a path in the repository, the newest day's of those that count for
    it; a resumed task's is the plan of the nearest task of `slugs` it came from until it has
    one of its own, and, when the line ends at a task no record holds now, the newest plan its
    branch adds against its base."""
    paths = settings_of(workspace.checkout).settings.paths
    folder = folder_of(workspace, record.task.slug, paths)
    files = (
        [path.name for path in folder.iterdir() if path.is_file()]
        if folder.is_dir()
        else []
    )
    search = names.searched(
        files, paths.plan_file, steps(workspace.state, record, slugs)
    )
    if search.plan is not None:
        return str(PurePosixPath(paths.plans) / search.plan)
    return on_branch(workspace, record, paths) if search.gone else None


def steps(state: Path, record: Record, slugs: Iterable[str]) -> Iterable[names.Step]:
    """The line the task's plan is searched by (`model/task/plans.py`, `walked`): `slugs`, or,
    for a feature in parts, its end's name alone, each with the day its task opened."""
    if in_parts(state, record):
        end = names.end_of(record.task.slug)
        return ((end, names.opened_day(record.task.opened)),)
    return names.walked(slugs, opened_of(state, record))


def opened_of(state: Path, record: Record) -> Callable[[str], datetime | None]:
    """The moment the record that holds a slug now opened (`opened_in`)."""
    return partial(opened_in, state, record)


def opened_in(state: Path, record: Record, slug: str) -> datetime | None:
    """The moment the record that holds `slug` now opened, the task's own from `record`; None
    for a slug no record holds. Each other record is read only when the search reaches it, and
    refused when it does not read."""
    if slug == record.task.slug:
        return record.task.opened
    held = task_file.named(state, (slug,))
    return held[0].task.opened if held else None


def on_branch(workspace: Workspace, record: Record, paths: Paths) -> str | None:
    """The newest plan file, by the day its name holds, that the task's branch adds against its
    base, as a path in the repository; None when it adds none, or its branch or base does not
    read here (`branch_paths.against_base`, with no fetch)."""
    git = ports.bound(workspace).git
    changes = branch_paths.against_base(git, workspace, record)
    if isinstance(changes, branch_paths.Unread):
        return None
    folder = PurePosixPath(paths.plans)
    added = added_in(git, workspace.checkout, changes, folder)
    named = names.latest(added, paths.plan_file)
    return str(folder / named) if named else None


def added_in(
    git: Git, checkout: Path, changes: branch_paths.Changes, folder: PurePosixPath
) -> tuple[str, ...]:
    """The names of the files right in `folder` that the branch adds: its merge base with the
    base holds none of them."""
    inside = (PurePosixPath(path) for path in changes.paths)
    return tuple(
        path.name
        for path in inside
        if path.parent == folder
        and git.show(checkout, changes.since, str(path)) is None
    )


def in_parts(state: Path, record: Record) -> bool:
    """Whether the task is a feature in parts: a task its `after` names is a part of it
    (`feature_parts.named_parts`); refused when one of those records does not read."""
    task = record.task
    if not task.after:
        return False
    named = (one.task for one in task_file.named(state, task.after))
    return bool(feature_parts.named_parts(task, named))


def plan_file(workspace: Workspace, slug: str, day: str | None) -> PlanFile:
    """`lem task plan-file SLUG [--date DAY]`: the plan's name, written on `day` or today; a
    feature in parts names its end's plan."""
    record = release.checked(workspace.state, slug)
    paths = settings_of(workspace.checkout).settings.paths
    written = names.day_of(day, clock.now().date())
    own = names.end_of(slug) if in_parts(workspace.state, record) else slug
    name = names.name(paths.plan_file, own, written)
    return PlanFile(
        slug=slug,
        pattern=paths.plan_file,
        name=name,
        path=str(PurePosixPath(paths.plans) / name),
        found=found(
            workspace, record, names.chain(slug, task_reads.visible(workspace.state))
        ),
    )
