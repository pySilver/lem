"""The test processes that a run of the checks before this one left (`app/landing/checks_left.py`):
a command's group whose run died works on in the task's worktree, and is found; a group whose
run lives, a process outside the worktree, and the caller's own are not."""

import os
import signal
import subprocess
import sys
import time
from typing import TYPE_CHECKING

import psutil
import pytest

from lem.app.landing import checks_left

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

# A command's group whose leader ends at once, as a run that died leaves its group: the forked
# child stays in the group, and the system takes it.
ORPHAN = (
    "import os, sys, time\n"
    "if os.fork():\n"
    "    os._exit(0)\n"
    "print(os.getpid(), flush=True)\n"
    "time.sleep(60)\n"
)
LIVE = "import time\ntime.sleep(60)\n"
REACH = 30.0


@pytest.fixture
def groups() -> Iterator[list[int]]:
    """The groups a case starts, each killed when the case ends."""
    started: list[int] = []
    yield started
    for group in started:
        try:
            os.killpg(group, signal.SIGKILL)
        except ProcessLookupError:
            continue


def orphaned(where: Path, groups: list[int]) -> int:
    """A process left in `where` by a group whose leader is gone; its id."""
    proc = subprocess.Popen(
        [sys.executable, "-I", "-c", ORPHAN],
        cwd=where,
        stdout=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    groups.append(proc.pid)
    assert proc.stdout is not None
    pid = int(proc.stdout.readline())
    proc.wait(timeout=REACH)
    deadline = time.monotonic() + REACH
    while psutil.Process(pid).ppid() != 1 and time.monotonic() < deadline:
        time.sleep(0.05)
    return pid


def test_a_group_whose_run_died_is_left_in_the_worktree(
    tmp_path: Path, groups: list[int]
) -> None:
    worktree = tmp_path / "worktrees" / "fix-the-login"
    (worktree / "tests").mkdir(parents=True)
    pid = orphaned(worktree / "tests", groups)
    assert checks_left.left(worktree) == (pid,)
    os.killpg(groups[-1], signal.SIGKILL)
    deadline = time.monotonic() + REACH
    while checks_left.left(worktree) and time.monotonic() < deadline:
        time.sleep(0.05)
    assert checks_left.left(worktree) == ()


def test_a_group_in_a_worktree_of_the_criterias_check_is_left_too(
    tmp_path: Path, groups: list[int]
) -> None:
    worktree = tmp_path / "worktrees" / "fix-the-login"
    red = tmp_path / "worktrees" / "fix-the-login.red-tip"
    red.mkdir(parents=True)
    pid = orphaned(red, groups)
    assert checks_left.left(worktree) == (pid,)


def test_a_group_whose_run_lives_and_one_elsewhere_are_not_left(
    tmp_path: Path, groups: list[int]
) -> None:
    worktree = tmp_path / "worktrees" / "fix-the-login"
    worktree.mkdir(parents=True)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    live = subprocess.Popen(
        [sys.executable, "-I", "-c", LIVE], cwd=worktree, start_new_session=True
    )
    groups.append(live.pid)
    orphaned(elsewhere, groups)
    assert checks_left.left(worktree) == ()
    live.kill()
    live.wait(timeout=REACH)
