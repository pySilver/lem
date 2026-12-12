"""A task's probe on real git in a throwaway repository (`docs/plans/2026-12-12-no-clone-in-a-
task-folder.md`): `lem probe add` makes a detached worktree beside the task's (criterion 1);
`lem uninstall` keeps the probe of an open task (criterion 2); `lem probe remove` removes each
probe of its task and nothing else (criterion 3), and keeps a probe a process runs in
(criterion 5); `lem land clean` removes the task's probes with its worktree (criterion 4).

Each probe a case removes is made by plain git, so that what fails before the change is the
command, never the case's own setup. The refusal of `lem session next` while a probe stands is a
unit case (`tests/unit/sessions/test_hand_over_probe.py`).
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from fakes.repo import run_git, write
from lem.adapters.git_cli import GitCli
from lem.app.tasks import where
from lem.cli import lazy
from lem.cli.uninstall import repos
from lem.cli.uninstall.report import Report
from lem.store import places
from unit.task.spaces import made, workspace

if TYPE_CHECKING:
    import pytest

EXPORT = "export-notes"
GIFT = "gift-note"
BRANCH = "feat/export-notes"
SLEEPER = "import time; time.sleep(600)"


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


# Criterion 1: a probe is a worktree under `.lem/worktrees/`, never a clone in the task's folder.


def test_probe_add_makes_a_detached_worktree_beside_the_tasks_at_the_commit_named(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    space = repository(tmp_path)
    first = run_git(space.checkout, "rev-parse", "HEAD")
    write(space.checkout, {"notes.txt": b"two\n"})
    run_git(
        space.checkout, "commit", "--quiet", "--all", "--message", "a second commit"
    )
    branches = run_git(space.checkout, "branch", "--list", "--format=%(refname)")
    code, out = called(
        capsys, "--repo", str(space.checkout), "probe", "add", EXPORT, "--at", first
    )
    assert code == 0, out
    path = (where.worktrees(space) / f"{EXPORT}.probe-1").resolve()
    assert json.loads(out)["result"]["path"] == str(path)
    assert path in standing(space)
    assert run_git(path, "rev-parse", "HEAD") == first
    assert (
        run_git(space.checkout, "branch", "--list", "--format=%(refname)") == branches
    )
    folder = places.task_folder(space.state, EXPORT)
    assert list(folder.rglob(".git")) == []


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


# Criterion 4: `lem land clean` removes the task's probes with its worktree.


def test_land_clean_removes_the_tasks_probes_with_its_worktree(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    space = committed(tmp_path)
    made(space, GIFT, status="dropped", branch="feat/gift-note")
    own = where.worktree(space, GIFT)
    run_git(
        space.checkout, "worktree", "add", "--quiet", "-b", "feat/gift-note", str(own)
    )
    left = probe(space, f"{GIFT}.probe-1")
    code, out = called(capsys, "--repo", str(space.checkout), "land", "clean", GIFT)
    assert code == 0, out
    assert not own.exists()
    assert not left.exists()
    assert standing(space) == {space.checkout.resolve()}


# Criterion 5: a probe a process runs in stays, and the refusal names it and why.


def test_probe_remove_keeps_a_probe_a_process_runs_in_and_names_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    space = repository(tmp_path)
    held = probe(space, f"{EXPORT}.probe-1")
    server = subprocess.Popen([sys.executable, "-c", SLEEPER], cwd=held)
    try:
        code, out = called(
            capsys, "--repo", str(space.checkout), "probe", "remove", EXPORT
        )
    finally:
        server.terminate()
        server.wait(timeout=60)
    assert code == 1, out
    refusal = json.loads(out)["refusal"]
    assert refusal["code"] == "probe"
    assert held.name in refusal["why"]
    assert str(server.pid) in refusal["why"]
    assert held.is_dir()
    assert held.resolve() in standing(space)
