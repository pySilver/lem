"""The paths one task's branch changes against its base, from this machine's git with no fetch
(`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, task 1).

The branch is the local one by its full ref, which no tag of the same name can answer, else
origin's as last fetched. The base is origin's as last fetched, by the name `bases.by_name` gives
with no fetch and no refusal: the landing reads that base (`app/landing/world.py:origin`) and the
task's branch was cut from it (`app/tasks/worktree.py:start_of`). The local base branch can lag
origin's and put the base's own files into the diff, so it is never read. The paths are those
from the merge base of the two to the branch's tip, so a file the base changed since the branch
was cut is not one of them.

`lem task overlaps` reads it for each other open task (`app/tasks/overlaps.py`), the items other
open tasks' branches add are read through it (`app/landing/backlog_elsewhere.py`), and the
cleanup of an ended task reads `between` for the items its branch never landed
(`app/landing/clean_items.py`). A branch, a base or a merge base that does not read is an
`Unread` with the reason, never a refusal: the caller names the task and says why its facts are
not complete.
"""

from typing import TYPE_CHECKING

from lem.app.tasks import bases
from lem.records.base import Frozen, Sha

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git import Git
    from lem.records.record import Record
    from lem.store.places import Workspace

HEADS = "refs/heads/"
NO_BRANCH = "it has no branch yet"
NOT_HERE = "its branch is not here"
NO_BASE = "its base is not known, since its feature names no branch that reads"
NO_COMMON = "its branch and its base share no commit"


def base_gone(name: str) -> str:
    """Why the base `name` does not read: origin's copy of it is not on this machine."""
    return f"its base origin/{name} is not here"


class Changes(Frozen, frozen=True, kw_only=True):
    """What a branch changes against its base: the branch's tip, the base's tip, their merge
    base (`since`) and the paths that differ from the merge base to the tip."""

    tip: Sha
    base: Sha
    since: Sha
    paths: tuple[str, ...]


class Unread(Frozen, frozen=True, kw_only=True):
    """Why a branch's changes do not read here."""

    why: str


def tip_of(git: Git, checkout: Path, branch: str) -> Sha | None:
    """The branch's tip: the local branch by its full ref, else origin's as last fetched;
    None when this machine has neither."""
    local = git.tip(checkout, f"{HEADS}{branch}")
    return local or git.remote_head(checkout, branch)


def between(git: Git, checkout: Path, tip: Sha, base: Sha) -> Changes | Unread:
    """The paths `tip` changes from its merge base with `base`; `Unread` when the two share
    no commit."""
    since = git.merge_base(checkout, base, tip)
    if since is None:
        return Unread(why=NO_COMMON)
    paths = git.changed_paths(checkout, since, tip)
    return Changes(tip=tip, base=base, since=since, paths=paths)


def against_base(git: Git, workspace: Workspace, record: Record) -> Changes | Unread:
    """The paths the branch of the task of `record` changes against origin's base of the task,
    as this machine's git has both, with no fetch; `Unread` with the reason when the task has
    no branch, or its branch, its base or their merge base is not here."""
    branch = record.task.branch
    if branch is None:
        return Unread(why=NO_BRANCH)
    checkout = workspace.checkout
    tip = tip_of(git, checkout, branch)
    if tip is None:
        return Unread(why=NOT_HERE)
    named = bases.by_name(workspace, record)
    if not named:
        return Unread(why=NO_BASE)
    base = git.remote_head(checkout, named)
    if base is None:
        return Unread(why=base_gone(named))
    return between(git, checkout, tip, base)
