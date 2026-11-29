"""The items each other open task's branch adds to the backlog folder, which count as open items
before an agent files one (`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, task 2):
`alike`, `file`, the review's facts and the proposal read them from here.

The tasks are those of Lem's state folder that did not end and have a branch
(`model/task/overlap.py`, `open_other`). Each branch is read through `app/tasks/branch_paths.py`,
from this machine's git with no fetch: an item is a file of the backlog folder that the branch
changes, that its merge base with origin's base does not have and that its tip has (the rule of
`filed_of` of the board, `board/views/branch.py`). It is read from git at that branch's tip,
never from the task's worktree. A branch that does not read adds no item here: `lem task
overlaps` names it with its reason.
"""

from typing import TYPE_CHECKING

from lem.app import task_reads
from lem.app.landing.backlog import FOLDER
from lem.app.tasks import branch_paths
from lem.model.landing import items
from lem.model.landing.elsewhere import Elsewhere
from lem.model.task import overlap

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from lem.ports.git import Git
    from lem.records.record import Record
    from lem.store.places import Workspace

UTF8 = "utf-8"


def in_folder(path: str) -> bool:
    """Whether `path` is an item of the backlog folder itself, not of a folder under it."""
    return path.endswith(".md") and path.rpartition("/")[0] == FOLDER


def read_added(
    git: Git, checkout: Path, changes: branch_paths.Changes, added: tuple[str, str]
) -> Elsewhere | None:
    """The item at the path of `added` as the tip of the branch of its task holds it, when
    the branch adds it: None for a file its merge base has, one its tip does not have, or one
    that is no item."""
    slug, path = added
    if not in_folder(path):
        return None
    if git.show(checkout, changes.since, path) is not None:
        return None
    body = git.show(checkout, changes.tip, path)
    if body is None:
        return None
    text = body.decode(UTF8, errors="replace")
    found = items.read(path, text)
    return None if found is None else Elsewhere(task=slug, entry=found, text=text)


def added_by(git: Git, workspace: Workspace, record: Record) -> Iterator[Elsewhere]:
    """Each item the branch of the task of `record` adds, as its tip holds it."""
    found = branch_paths.against_base(git, workspace, record)
    if isinstance(found, branch_paths.Unread):
        return
    checkout, slug = workspace.checkout, record.task.slug
    read = (read_added(git, checkout, found, (slug, path)) for path in found.paths)
    yield from filter(None, read)


def others(git: Git, workspace: Workspace, slug: str) -> tuple[Elsewhere, ...]:
    """Each item that the branch of an open task other than `slug` adds to the backlog
    folder, by task and path."""
    records = task_reads.surveyed(workspace.state).records
    tasks = (one for one in records if overlap.open_other(slug, one.task))
    return tuple(found for one in tasks for found in added_by(git, workspace, one))


def keys_of(git: Git, workspace: Workspace, slug: str) -> frozenset[str]:
    """The key of each item that the branch of an open task other than `slug` adds,
    `SLUG:PATH`."""
    return frozenset(one.key for one in others(git, workspace, slug))
