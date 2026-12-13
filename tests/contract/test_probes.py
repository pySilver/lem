"""A task's probe on real git in a throwaway repository (`docs/plans/2026-12-12-no-clone-in-a-
task-folder.md`): `lem uninstall` removes no worktree of an open task, its probe kept
(criterion 2); `lem probe remove` removes each probe of its task and nothing else, the task's own
worktree and branch and another task's probe kept (criterion 3). And
`docs/plans/2026-12-13-uninstall-keeps-worktrees-outside-lem.md`, criterion 4: `lem uninstall`
with the answer `all` leaves the developer's own worktree outside `.lem/worktrees/`, on a disk
that is not connected, registered and with its staged change.

Each probe a case removes is made by plain git, so that what fails before the change is the
command, never the case's own setup.
"""

import json
import os
from pathlib import Path
from typing import TYPE_CHECKING

from fakes.repo import git_env, run_git, write
from lem.adapters.git_cli import GitCli
from lem.app.tasks import where
from lem.cli import lazy
from lem.cli.uninstall import repos
from lem.cli.uninstall.report import Report
from unit.task.spaces import made, workspace

if TYPE_CHECKING:
    import pytest

    from lem.store import places

EXPORT = "export-notes"
GIFT = "gift-note"
BRANCH = "feat/export-notes"
ENDED = "the-ended-task"
STAGED = "staged-of-his.txt"


def committed(tmp_path: Path) -> places.Workspace:
    """A workspace with no origin whose `main` has one commit; its `.lem/` is not committed,
    so Lem reads its settings from the working file."""
    space = workspace(tmp_path / "shop")
    write(space.checkout, {"notes.txt": b"one\n"})
    run_git(space.checkout, "add", "notes.txt")
    run_git(space.checkout, "commit", "--quiet", "--message", "the first commit")
    return space


def repository(tmp_path: Path) -> places.Workspace:
    """A workspace whose `main` has one commit, with the open tasks export-notes and
    gift-note."""
    space = committed(tmp_path)
    made(space, EXPORT)
    made(space, GIFT)
    return space


def probe(space: places.Workspace, name: str) -> Path:
    """A detached worktree `name` under `.lem/worktrees/` at `main`, made by git alone."""
    path = where.worktrees(space) / name
    run_git(space.checkout, "worktree", "add", "--quiet", "--detach", str(path), "main")
    return path


def standing(space: places.Workspace) -> set[Path]:
    """The worktrees git registers in the repository, the main checkout's too."""
    listed = run_git(space.checkout, "worktree", "list", "--porcelain")
    lines = listed.splitlines()
    return {
        Path(line.removeprefix("worktree ")).resolve()
        for line in lines
        if line.startswith("worktree ")
    }


def called(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str]:
    """`lem ARGV` in this process: its exit code and its standard output."""
    code = lazy.main(list(argv))
    return code, capsys.readouterr().out


# Criterion 2: a probe of an open task is that task's, so `lem uninstall` keeps it.


def test_uninstall_keeps_the_probe_of_an_open_task(tmp_path: Path) -> None:
    space = repository(tmp_path)
    kept = probe(space, f"{EXPORT}.probe-1")
    git = GitCli(environ=os.environ)
    report = Report()
    repos.removed_trees(git, repos.read(space.checkout, git), report)
    assert kept.is_dir()
    assert kept.resolve() in standing(space)
    assert report.removed == []


# Criterion 3: `lem probe remove SLUG` removes each probe of that task, and nothing else.


def test_probe_remove_takes_each_probe_of_its_task_and_nothing_else(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    space = repository(tmp_path)
    own = where.worktree(space, EXPORT)
    run_git(
        space.checkout, "worktree", "add", "--quiet", "-b", BRANCH, str(own), "main"
    )
    first, second = probe(space, f"{EXPORT}.probe-1"), probe(space, f"{EXPORT}.probe-2")
    other = probe(space, f"{GIFT}.probe-1")
    code, out = called(capsys, "--repo", str(space.checkout), "probe", "remove", EXPORT)
    assert code == 0, out
    assert json.loads(out)["result"]["removed"] == [first.name, second.name]
    assert not first.exists()
    assert not second.exists()
    found = standing(space)
    assert {own.resolve(), other.resolve()} <= found
    assert first.resolve() not in found
    assert run_git(space.checkout, "rev-parse", "--verify", f"refs/heads/{BRANCH}")


# Criterion 4 of the uninstall plan: the developer's own worktree on a disk that is not
# connected keeps its entry and its index after `all`.


def test_uninstall_all_keeps_a_worktree_outside_lem_whose_disk_is_away(
    tmp_path: Path,
) -> None:
    space = committed(tmp_path)
    made(space, ENDED, status="dropped", branch=f"fix/{ENDED}")
    ended = where.worktrees(space) / ENDED
    run_git(
        space.checkout, "worktree", "add", "--quiet", "-b", f"fix/{ENDED}", str(ended)
    )
    disk = tmp_path / "Ext"
    his = disk / "shop-feature"
    run_git(space.checkout, "worktree", "add", "--quiet", "-b", "feat/his", str(his))
    write(his, {STAGED: b"his change\n"})
    run_git(his, "add", STAGED)
    away = disk.rename(tmp_path / "Ext-not-connected")
    git = GitCli(environ=git_env())
    repos.cleaned(git, repos.read(space.checkout, git), Report(), remove=True)
    assert not ended.exists()
    away.rename(disk)
    assert his.resolve() in standing(space)
    assert run_git(his, "diff", "--cached", "--name-only") == STAGED
