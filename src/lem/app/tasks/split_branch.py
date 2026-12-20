"""The feature's branch of a split: `feature/NAME` in the feature's worktree, cut from origin's
base after a fetch (`worktree.py`), and pushed to origin, so that each part is cut from it
(`bases.py`).

A worktree that is there on `feature/NAME` is taken as it is, and a branch origin has already is
not pushed again: a split run again after a cut makes only what is missing. A worktree there on
another branch is refused with the git commands that put it on the feature's branch. A feature
split at the owner's build of its plan has that plan on record, the plan of the whole, which
each part reads in its base: its commits go onto `feature/NAME`, and a feature's branch that
lacks the plan is refused with the commands that take them there (`split_plan.py`).
"""

from typing import TYPE_CHECKING

from lem.app import branch_writes, publication
from lem.app.tasks import heads, ports, split_plan, worktree
from lem.kernel.errors import Refusal
from lem.ports.git_facts import GitRefused
from lem.records.base import Frozen
from lem.settings.load import base_of, team_of
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record
    from lem.store.places import Workspace

PREFIX = "feature/"


class Branched(Frozen, frozen=True, kw_only=True):
    """The feature's branch and worktree, whether this call made the worktree and pushed the
    branch, and the line the cut said when origin did not answer."""

    branch: str
    worktree: str
    made: bool = False
    pushed: bool = False
    said: str | None = None


def pushed(workspace: Workspace, path: Path, branch: str) -> bool:
    """Push the branch's tip to origin when origin has no such branch; whether it pushed.
    A branch the settings read now protect is refused, and nothing is pushed
    (`app/branch_writes.py`)."""
    git = ports.bound(workspace).git
    if git.remote_head(workspace.checkout, branch) is not None:
        return False
    tip = git.tip(workspace.checkout, heads.HEADS + branch)
    sent = None
    if tip is not None:
        base = base_of(team_of(workspace.checkout))
        publication.check("branch", branch)
        publication.history(git, path, f"origin/{base}", tip)
        branch_writes.check(workspace.checkout, branch, "pushes")
        sent = git.push(path, branch, None, commit=tip)
    if sent is None or isinstance(sent, GitRefused):
        why = "git has no commit on it" if sent is None else sent.said
        raise Refusal(
            "push",
            f"the feature's branch {branch} did not reach origin: {why}",
            "correct what git says, then run lem task split again: it makes only what is "
            "missing",
        )
    return True


def moved(workspace: Workspace, record: Record, path: Path, on: str) -> Refusal:
    """The refusal of a feature whose worktree `path` is on the branch `on`, with the git
    commands that put it on the feature's branch, with the plan on record
    (`split_plan.py`)."""
    slug = record.task.slug
    branch = PREFIX + slug
    base = base_of(team_of(workspace.checkout))
    way = split_plan.switched(path, record, (on, branch, base))
    return Refusal(
        "split-worktree",
        f"the worktree of {slug}, {path}, is on {on}, and a feature's worktree is on "
        f"{branch}, cut from origin's {base}",
        f"commit on {on} what the feature still needs, then {way}, and run lem task split "
        f"{slug} again",
    )


def elsewhere(workspace: Workspace, record: Record, branch: str) -> None:
    """Refuse a feature whose worktree is there on another branch (an investigation makes
    one on TYPE/NAME, a lead its plan), with the git commands that put it on the feature's
    branch."""
    path = worktree.where.worktree(workspace, record.task.slug)
    found = heads.branch_on(path) if path.exists() else branch
    if found != branch:
        raise moved(workspace, record, path, found or "no branch")


def branched(workspace: Workspace, slug: str) -> Branched:
    """The feature's worktree on `feature/NAME` with its plan on record, and that branch on
    origin."""
    record = tasks.read(workspace.state, slug)
    branch = PREFIX + slug
    elsewhere(workspace, record, branch)
    made = worktree.made(ports.bound(workspace), workspace, record, (branch, None))
    path = worktree.where.worktree(workspace, slug)
    base = base_of(team_of(workspace.checkout))
    split_plan.held(workspace, record, path, (branch, base))
    return Branched(
        branch=branch,
        worktree=made.worktree,
        made=made.made,
        pushed=pushed(workspace, path, branch),
        said=made.said,
    )
