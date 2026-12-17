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
import select
import shutil
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

import psutil
import pytest
from msgspec.structs import replace

from fakes.records import record
from fakes.repo import git_env, run_git, write
from lem.adapters.git_cli import GitCli
from lem.app.landing import clean, frame
from lem.app.tasks import probes_gone, probes_looked, where
from lem.cli import lazy
from lem.cli.uninstall import repos
from lem.cli.uninstall.report import Report
from lem.kernel.errors import Refusal
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.landing.worlds import MERGED, world
from unit.task.spaces import made, workspace

if TYPE_CHECKING:
    from collections.abc import Generator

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


@pytest.fixture
def pids(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """Only the case's own children. Leave psutil's reads of each PID real."""
    children: list[int] = []
    monkeypatch.setattr(psutil, "pids", children.copy)
    monkeypatch.setattr(probes_looked, "caller", frozenset)
    return children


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


# Criterion 1 of keep-busy-probes: the second probe comes into use while the first goes.


def landed(space: places.Workspace) -> frame.Context:
    """A merged branch with its worktree still due for cleanup."""
    own = where.worktree(space, EXPORT)
    run_git(
        space.checkout, "worktree", "add", "--quiet", "-b", BRANCH, str(own), "main"
    )
    tip = run_git(own, "rev-parse", "HEAD")
    merged = replace(MERGED, merged_head=tip)
    ended = record(EXPORT, status="landed", branch=BRANCH)
    stored = tasks.create(
        space.state, replace(ended, landing=Landing(phase="merged", merged=merged))
    )
    return frame.Context(
        ports=frame.bound(space),
        workspace=space,
        record=stored,
        world=world(branch=BRANCH, tip=tip, local=tip, local_in_base=True),
    )


# The child signals readiness outside both probes. Only the new program or the
# child after chdir can signal entry. Both wait for EOF before they leave.
CHILD = """
import os
import sys

os.write(1, b'R')
if os.read(0, 1):
    target = sys.argv[1]
    if os.path.isfile(target):
        os.execl(target, target, '-I', '-B', '-S', '-c',
                 "import os; os.write(1, b'E'); os.read(0, 1)")
    os.chdir(target)
    os.write(1, b'E')
    os.read(0, 1)
"""


@contextmanager
def enters_during_removal(
    monkeypatch: pytest.MonkeyPatch, first: Path, second: Path, entry: str
) -> Generator[int]:
    """Start outside the probes, then enter the second before the first removal returns."""
    target = second
    if entry == "exe":
        # uv's Python loads libpython relative to its executable on macOS.
        target = second / "bin" / "worker"
        target.parent.mkdir()
        (second / "lib").symlink_to(Path(sys.base_prefix) / "lib")
        shutil.copy(sys.executable, target)
    command = [sys.executable, "-I", "-B", "-c", CHILD, str(target)]
    remove = probes_gone.by_git
    with subprocess.Popen(
        command, cwd=first.parent, stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as child:
        control, reply = child.stdin, child.stdout
        assert control is not None and reply is not None
        assert select.select([reply], [], [], 60)[0]
        assert reply.read(1) == b"R"

        def enter() -> None:
            control.write(b"G")
            control.flush()
            assert select.select([reply], [], [], 60)[0]
            assert reply.read(1) == b"E", child.poll()
            current = psutil.Process(child.pid)
            if entry == "exe":
                assert Path(current.cwd()) == first.parent.resolve()
                assert Path(current.exe()) == target.resolve()
            else:
                assert Path(current.cwd()) == second.resolve()

        def by_git(checkout: Path, probe: Path) -> probes_gone.Kept | None:
            if probe == first:
                enter()
            return remove(checkout, probe)

        monkeypatch.setattr(probes_gone, "by_git", by_git)
        yield child.pid


def check_refusal(refusal: Refusal, busy: Path, pid: int) -> None:
    assert refusal.code == "probe"
    assert busy.name in refusal.why
    assert str(pid) in refusal.why
    assert psutil.Process(pid).name() in refusal.why
    assert f"lem probe remove {EXPORT} --probe {busy.name}" in refusal.fix
    # The fix tells the agent to stop the process first, not only to run the command again.
    assert probes_gone.HELD.format(slug=EXPORT, name=busy.name) in refusal.fix


def removal_refusal(
    space: places.Workspace, context: frame.Context | None
) -> Refusal | None:
    try:
        if context is None:
            probes_gone.remove(space.checkout, EXPORT, None)
        else:
            clean.act(context)
    except Refusal as refused:
        return refused
    return None


@pytest.mark.parametrize(
    ("action", "entry"), [("remove", "cwd"), ("clean", "cwd"), ("remove", "exe")]
)
def test_a_probe_that_becomes_busy_during_removal_stays(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    pids: list[int],
    action: str,
    entry: str,
) -> None:
    space = committed(tmp_path)
    context = landed(space) if action == "clean" else None
    if context is None:
        made(space, EXPORT)
    first, second, third = (probe(space, f"{EXPORT}.probe-{n}") for n in (1, 2, 3))
    with enters_during_removal(monkeypatch, first, second, entry) as pid:
        pids.append(pid)
        refusal = removal_refusal(space, context)
        assert not first.exists()
        assert not third.exists()
        assert second.is_dir(), "Git removed the busy probe"
        found = standing(space)
        assert second.resolve() in found
        assert first.resolve() not in found
        assert third.resolve() not in found
        assert refusal is not None
        check_refusal(refusal, second, pid)
        assert first.name in refusal.why and third.name in refusal.why
        if context is not None:
            assert context.worktree.is_dir()
            assert context.worktree.resolve() in found
            assert tasks.read(space.state, EXPORT) == context.record
        with pytest.raises(Refusal) as retry:
            probes_gone.remove(space.checkout, EXPORT, second.name)
        check_refusal(retry.value, second, pid)
        assert second.is_dir()
        assert second.resolve() in standing(space)

    pids.clear()
    if context is None:
        other = probe(space, f"{EXPORT}.probe-3")
        removed = probes_gone.remove(space.checkout, EXPORT, second.name)
        assert removed.removed == (second.name,)
        assert other.is_dir()
        assert other.resolve() in standing(space)
    else:
        clean.act(context)
        assert not context.worktree.exists()
        assert context.worktree.resolve() not in standing(space)
        landing = tasks.read(space.state, EXPORT).landing
        assert landing is not None and landing.phase == "ended"
    assert not second.exists()
    assert second.resolve() not in standing(space)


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
