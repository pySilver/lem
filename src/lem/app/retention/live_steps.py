"""The rule of a live step (`model/retention/needed.py`) as the prune reads it, twice for each
old ended task (task 2 of `docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`).

The first check takes the run's one read and no git: a task a live step needs there stays whole,
and the run names it with its reason. The last check (`last`) is the one `store/retention/
wipe.py` makes under the workspace lock and the task's lock, on every record read again there,
with git's worktree list read again for that task just before its rename: the worktree at the
task's path, or any that holds its branch, the fact the cleanup refuses on (`app/landing/clean.
py` `place_facts`, `git.registered`), so that the prune keeps what the cleanup keeps. A task
with no branch had no worktree of Lem's. A list of git's that does not read keeps the task, and
the run names it among what was skipped.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.tasks import ports, where
from lem.kernel.errors import Fault, Refusal
from lem.model.retention import needed
from lem.store import places
from lem.store.retention.answer import Needed
from lem.store.retention.run import aged_of

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from lem.ports.git import GitBranches
    from lem.records.record import Record
    from lem.store.retention.run import Found
    from lem.store.retention.wipe import Need


def first(found: Found) -> tuple[list[Record], tuple[Needed, ...]]:
    """The old tasks of `found` that no live step needs in its read, and each one a live step
    needs there, with its reason."""
    pairs = whys_of(found)
    going = [record for record, why in pairs if why is None]
    return going, tuple(kept_of(pairs))


def whys_of(found: Found) -> list[tuple[Record, str | None]]:
    """Each old task of `found`, with why a live step needs it in that read, or None."""
    return [(one, first_why(one, found.records)) for one in aged_of(found)]


def first_why(record: Record, every: tuple[Record, ...]) -> str | None:
    """Why a live step needs the old task of `record` in the run's read, with no git."""
    return needed.why(record, every, worktree=None)


def kept_of(pairs: list[tuple[Record, str | None]]) -> Iterator[Needed]:
    """Each task of `pairs` that a live step needs, with its reason."""
    for record, why in pairs:
        if why is not None:
            yield Needed(task=record.task.slug, why=why)


def last(state: Path, git: GitBranches | None) -> Need:
    """The last check of a live step for the state folder `state`, with `git`, or the git of
    its main checkout when None (`run.pruned`): a test gives its own."""
    return partial(checked, state, git)


def checked(
    state: Path, git: GitBranches | None, record: Record, every: tuple[Record, ...]
) -> str | None:
    """Why a live step needs the old task of `record`, on `every` record and the worktree git
    lists for it now; a Refusal when git's list does not read."""
    return needed.why(record, every, worktree=listed(state, git, record))


def listed(state: Path, git: GitBranches | None, record: Record) -> str | None:
    """The path of the worktree git lists for the task, at its path or on its branch, or
    None."""
    branch = record.task.branch
    if branch is None:
        return None
    workspace = workspace_of(state)
    lister = ports.bound(workspace).git if git is None else git
    path = workspace.lem / where.WORKTREES / record.task.slug
    try:
        found = lister.registered(workspace.checkout, path, branch)
    except (Fault, OSError) as error:
        raise unread(record.task.slug, error) from error
    return None if found is None else found.path


def unread(slug: str, error: Exception) -> Refusal:
    """Why the task stays when git's list of worktrees does not read."""
    return Refusal(
        "worktrees-unread",
        f"{slug} stays: git's list of worktrees does not read: {error}",
        "the owner checks that git runs in the main checkout; the next prune checks again",
    )


def workspace_of(state: Path) -> places.Workspace:
    """The workspace of the state folder `state`: `.lem/state/` of its main checkout."""
    return places.Workspace(checkout=state.parent.parent, lem=state.parent, state=state)
