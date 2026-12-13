"""`lem task overlaps SLUG PATH...`: each other open task whose branch changes one of PATHs, for
the brief of a builder of the task SLUG
(`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, task 1).

A PATH may be written as Git names it, with `./` before it, or as an absolute path under the
worktree that holds the call's folder (`--repo`, else the working one): each takes its Git form,
from the top of that worktree, before the match (`model/task/overlap.py`), and one that leaves the
worktree refuses the whole call. An absolute PATH is under the worktree when a prefix of it
resolves to the worktree's top (`store/places.py`, `under`). Whether its file exists plays no
part, so a file only another task's branch adds is found too.

Only the tasks of Lem's state folder are read, so a branch that is no Lem task is never named. A
task that ended, a task with no branch yet (also a queued or shaping one whose open named a branch
that does not read), the feature SLUG is a part of (its branch is the part's base) and a task whose
branch shares no path with PATHs are left out (`model/task/overlap.py`, which also says when a
path meets a PATH). Each file in common
carries the lines the other branch changes in it, as ranges of the file at the merge base, each
with the line git names in its hunk's header: the facts that let a builder say where its change
and the other one meet, with no read of the other branch. A task whose branch, base or merge base
does not read is listed with no file and the reason, so that the builder knows its facts are not
complete. The command reads this machine's git with no fetch (`app/tasks/branch_paths.py`) and
writes nothing: no record, no folder.
"""

from typing import TYPE_CHECKING

from lem.app import task_reads
from lem.app.tasks import branch_paths, ports
from lem.model.task import overlap
from lem.ports.git_facts import Lines
from lem.records.base import Frozen, Slug
from lem.records.task import Status
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git import Git
    from lem.records.record import Record


class Shared(Frozen, frozen=True, kw_only=True):
    """A file both tasks change, with the lines the other branch changes in it."""

    path: str
    lines: tuple[Lines, ...]


class Met(Frozen, frozen=True, kw_only=True):
    """Another open task whose branch changes a file of the call: its slug, status and branch,
    the files in common, and why they are not known when its branch does not read."""

    slug: Slug
    status: Status
    branch: str
    files: tuple[Shared, ...]
    why: str | None = None


def shown_of(
    record: Record, files: tuple[Shared, ...] = (), why: str | None = None
) -> Met:
    """The task of `record` as the call names it, with `files` in common, or `why` they are
    not known."""
    task = record.task
    return Met(
        slug=task.slug,
        status=task.status,
        branch=task.branch or "",
        files=files,
        why=why,
    )


def shared_of(
    git: Git, checkout: Path, changes: branch_paths.Changes, path: str
) -> Shared:
    """A file in common, with the lines the other branch changes in it since its merge base."""
    lines = git.changed_lines(checkout, changes.since, changes.tip, path)
    return Shared(path=path, lines=lines)


def met(
    git: Git, workspace: places.Workspace, record: Record, asked: overlap.Paths
) -> Met | None:
    """The task of `record` as the call lists it: with its files in common, with the reason
    when its branch does not read, or None when its branch changes none of `asked` or is not
    made yet."""
    found = branch_paths.against_base(git, workspace, record)
    if isinstance(found, branch_paths.Unread):
        if found.why == branch_paths.NOT_HERE and overlap.uncut(record.task):
            return None
        return shown_of(record, why=found.why)
    shared = overlap.common(asked, found.paths)
    if not shared:
        return None
    checkout = workspace.checkout
    files = tuple(shared_of(git, checkout, found, path) for path in shared)
    return shown_of(record, files)


def found(
    git: Git, workspace: places.Workspace, slug: str, asked: overlap.Paths
) -> tuple[Met, ...]:
    """Each other open task whose branch changes one of `asked`, or does not read; refused
    when there is no task `slug`."""
    tasks.read(workspace.state, slug)
    records = task_reads.surveyed(workspace.state).records
    listed = (
        met(git, workspace, one, asked) for one in overlap.open_others(slug, records)
    )
    return tuple(filter(None, listed))


def git_form(top: Path, asked: str) -> str:
    """The PATH `asked` as Git names it in the worktree whose top is `top`; refused when it
    leaves that worktree."""
    if not asked.startswith("/"):
        return overlap.git_form(asked, asked, str(top))
    steps = places.under(top, asked)
    if steps is None:
        raise overlap.outside(asked, str(top))
    return overlap.git_form(asked, steps, str(top))


def overlaps(folder: Path, slug: str, asked: overlap.Paths) -> tuple[Met, ...]:
    """`lem task overlaps SLUG PATH...` for the workspace of `folder`, each PATH read from the
    top of the worktree that holds `folder`."""
    workspace = places.workspace(folder)
    top = places.top_of(folder)
    paths = tuple(git_form(top, one) for one in asked)
    git = ports.bound(workspace).git
    return found(git, workspace, slug, paths)
