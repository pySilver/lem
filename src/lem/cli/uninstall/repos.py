"""The repositories of the board's list as `lem uninstall` reads and cleans them: the open
tasks, the task worktrees under `.lem/worktrees/` and the task branches that still exist.

A worktree goes by its own `git worktree remove`, which drops its own entry, so git keeps no
record of it, and never by a removal of its folder; git refuses one with changes no commit
holds. No `git worktree prune` runs: it acts on every worktree of the repository and drops the
entry and the index of one on a volume that is not mounted (`adapters/git_cli_worktrees.py`).
The worktree of an open task, the state of its repository and every task branch stay. The
state goes only when no step of its repository failed, and only when its open tasks, read again
just before, are those the owner read: a task opened after his answer keeps its record.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.app.tasks.where import WORKTREES
from lem.board import workspaces
from lem.cli.uninstall import computer
from lem.kernel import fence
from lem.kernel.errors import Refusal
from lem.store import places, tasks
from lem.store.retention.rules import ENDED

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.adapters.git_cli import GitCli
    from lem.cli.uninstall.report import Report
    from lem.records.task import Task


class Repo(msgspec.Struct, frozen=True, kw_only=True):
    """One repository: its main checkout, the slugs of its open tasks, the folders under
    `.lem/worktrees/`, and the task branches that still exist."""

    root: Path
    open: tuple[str, ...]
    trees: tuple[Path, ...]
    branches: tuple[str, ...]

    @property
    def state(self) -> Path:
        """The repository's `.lem/state/`."""
        return self.root / places.STATE

    @property
    def worktrees(self) -> Path:
        """The repository's `.lem/worktrees/`."""
        return self.root / ".lem" / WORKTREES


def listed(home: Path, git: GitCli) -> tuple[Repo, ...]:
    """Each repository of the board's list; refused when one is not there, since its open
    tasks cannot be read."""
    names = workspaces.listed(home)
    return tuple(read(Path(name), git) for name in names)


def read(root: Path, git: GitCli) -> Repo:
    """One repository as it is now."""
    fence.inside_test_root(root)
    if not root.is_dir():
        raise Refusal(
            "uninstall-workspace",
            f"the repository {root} of the board's list is not there, so Lem cannot read "
            "its open tasks",
            f"the owner makes {root} available again, or takes it off the list with "
            f"lem serve remove {root}",
        )
    records = [record.task for record in tasks.every(root / places.STATE)]
    named = sorted({task.branch for task in records if task.branch})
    folder = root / ".lem" / WORKTREES
    trees = (
        sorted(one for one in folder.iterdir() if one.is_dir())
        if folder.is_dir()
        else []
    )
    return Repo(
        root=root,
        open=still_open(records),
        trees=tuple(trees),
        branches=tuple(
            one for one in named if git.commit_at(root, f"refs/heads/{one}")
        ),
    )


def still_open(records: Iterable[Task]) -> tuple[str, ...]:
    """The slugs of the tasks of `records` that have not ended."""
    return tuple(task.slug for task in records if task.status not in ENDED)


def guarded(repos: tuple[Repo, ...], *, force: bool) -> None:
    """Refused, before any removal, while a repository has an open task and the owner did not
    say `--force`."""
    opened = [f"{slug} in {repo.root}" for repo in repos for slug in repo.open]
    if opened and not force:
        named = ", ".join(opened)
        raise Refusal(
            "uninstall-open-tasks",
            f"these tasks are open: {named}",
            "the owner lands or drops each of them, or runs lem uninstall --force, which "
            "keeps their worktrees, their branches and the state of their repositories",
        )


def cleaned(git: GitCli, repo: Repo, report: Report, *, remove: bool) -> None:
    """The repository's task branches stay; its state and worktrees go when `remove`, when
    none of its tasks is open and no step of it failed."""
    for branch in repo.branches:
        report.stays(f"the branch {branch} of {repo.root}")
    failed = len(report.failed)
    if remove:
        removed_trees(git, repo, report)
    if remove and not repo.open and len(report.failed) == failed:
        emptied(repo, report)
        if len(report.failed) == failed:
            computer.removed(repo.state, report)
            return
    for place in (repo.state, repo.worktrees):
        if place.exists():
            report.stays(str(place))


def emptied(repo: Repo, report: Report) -> None:
    """The worktrees' folder emptied, then the open tasks read again; each is a step that fails
    on its own, and a failed one keeps the state."""
    with report.step(str(repo.worktrees), f"the owner looks into {repo.worktrees}"):
        computer.emptied(repo.worktrees)
    with report.step(str(repo.state), "the owner runs lem uninstall again"):
        unchanged(repo)


def unchanged(repo: Repo) -> None:
    """Refused when the open tasks of the repository's state are not those the owner read."""
    now = still_open(record.task for record in tasks.every(repo.state))
    if now != repo.open:
        raise Refusal(
            "uninstall-changed",
            f"the open tasks of {repo.root} changed after the owner's answer, from "
            f"{in_words(repo.open)} to {in_words(now)}, so {repo.state} stays",
            "the owner runs lem uninstall again and reads the new list",
        )


def in_words(slugs: tuple[str, ...]) -> str:
    """The slugs in words: `none` for no slug."""
    return ", ".join(slugs) or "none"


def removed_trees(git: GitCli, repo: Repo, report: Report) -> None:
    """Each worktree of an ended task by its own `git worktree remove`, which drops its own
    entry; no prune runs, since a prune acts on every worktree of the repository and drops the
    entry and the index of one on a volume that is not mounted. A folder whose name up to its
    first dot is an open task's slug stays: the task's own worktree, a probe of it
    (`SLUG.probe-N`) and a worktree of a check of its criteria that runs (`SLUG.red-*`); a slug
    holds no dot."""
    for tree in repo.trees:
        slug = tree.name.partition(".")[0]
        if slug in repo.open:
            report.stays(f"the worktree {tree} of the open task {slug}")
            continue
        with report.step(
            f"git worktree remove {tree}",
            f"the owner reads git's words, then runs git worktree remove {tree}",
        ):
            git.worktree_remove(repo.root, tree)
            report.gone(f"the worktree {tree}")
