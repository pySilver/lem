"""Refusals of probe removal, with plain folders in place of worktrees.

A removal of a probe by a name that does not stand refuses, and its fix never sends the agent
to the removal of every probe of the task
(`docs/plans/2026-12-13-a-missing-probe-never-suggests-task-wide-removal.md`, criterion 1).

For a busy probe, the refusal comes after Lem tries the other probes, even if a process
ends while Lem reads its name.
"""

import os
import re
from typing import TYPE_CHECKING, Any, Self
from unittest.mock import Mock, call

import psutil
import pytest

from lem.app.tasks import probes_gone, probes_looked, where
from lem.kernel.errors import Refusal
from lem.store import places
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "export-notes"
IDLE = f"{SLUG}.probe-1"
# A removal of the whole task: the command with no `--probe` after its slug.
WHOLE_TASK = re.compile(rf"lem probe remove {SLUG}(?! --probe)")


@pytest.mark.parametrize(
    "name",
    [
        pytest.param(f"{SLUG}.probe-2", id="removed-already"),
        pytest.param(f"{SLUG}.probe-3", id="typo"),
    ],
)
def test_a_probe_that_does_not_stand_is_refused_with_no_removal_of_the_whole_task(
    tmp_path: Path, name: str
) -> None:
    """Criterion 1: with A's `export-notes.probe-1` in place, B's removal of
    `export-notes.probe-2` a second time, or of the typo `export-notes.probe-3`, refuses with
    `no-probe`; the fix sends B to the name `lem probe add export-notes` printed, says a probe
    removed already needs no second removal and to add no probe, and names no removal of the
    whole task; A's probe stays."""
    space = workspace(tmp_path / "shop")
    idle = where.worktrees(space) / IDLE
    idle.mkdir()
    with pytest.raises(Refusal) as refused:
        probes_gone.remove(space.checkout, SLUG, name)
    assert refused.value.code == "no-probe"
    fix = refused.value.fix
    assert WHOLE_TASK.search(fix) is None, fix
    assert f"lem probe add {SLUG}" in fix, fix
    assert "removed" in fix, fix
    assert "add no probe" in fix, fix
    assert idle.is_dir()


def three_probes(space: places.Workspace) -> tuple[Path, Path, Path]:
    """The probes 1 to 3 of `SLUG`, as plain folders."""
    first, busy, last = (
        where.worktrees(space) / f"{SLUG}.probe-{n}" for n in (1, 2, 3)
    )
    for probe in (first, busy, last):
        probe.mkdir()
    return first, busy, last


def holder_in(folder: Path) -> Mock:
    """The process 42, `worker`, whose working folder is `folder` as the system gives it."""
    holder = Mock()
    holder.as_dict.return_value = {
        "pid": 42,
        "name": "worker",
        "cwd": str(folder.resolve()),
        "exe": None,
    }
    return holder


def check_busy_kept(
    refused: Refusal, remove: Mock, checkout: Path, probes: tuple[Path, Path, Path]
) -> None:
    """Git removed the first and the last probe, and the refusal names the busy one, its
    process and its own retry."""
    first, busy, last = probes
    assert remove.call_args_list == [call(checkout, first), call(checkout, last)]
    assert refused.code == "probe"
    assert busy.name in refused.why
    assert "42" in refused.why and "worker" in refused.why
    assert f"lem probe remove {SLUG} --probe {busy.name}" in refused.fix


def test_a_process_exit_during_the_last_scan_keeps_the_busy_probe_refusal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    space = workspace(tmp_path / "shop")
    probes = three_probes(space)
    remove = Mock(return_value=None)
    monkeypatch.setattr(probes_gone, "by_git", remove)

    ended = Mock()
    ended.as_dict.side_effect = SystemError("proc_cmdline")
    ended.is_running.return_value = False
    processes = {42: holder_in(probes[1]), 43: ended}
    monkeypatch.setattr(probes_looked, "caller", frozenset)
    monkeypatch.setattr(psutil, "pids", Mock(side_effect=[[], [42], [42, 43]]))
    monkeypatch.setattr(psutil, "Process", processes.__getitem__)

    with pytest.raises(Refusal) as refused:
        probes_gone.cleared(space, SLUG)
    check_busy_kept(refused.value, remove, space.checkout, probes)


def test_a_parent_exit_during_the_last_scan_keeps_the_busy_probe_refusal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Review 2, must-fix 2: the process above this one ends while the third look walks up
    from this one, and psutil's read of its parent's pid raises `NoSuchProcess`."""
    space = workspace(tmp_path / "shop")
    probes = three_probes(space)
    remove = Mock(return_value=None)
    monkeypatch.setattr(probes_gone, "by_git", remove)

    # psutil's walk up reads the lowest pid from `pids` until a real call has set it.
    psutil.pids()
    reads: list[int] = []
    faked: dict[int | None, Any] = {42: holder_in(probes[1])}

    class Process(psutil.Process):
        """psutil's own process, but the fake 42, and a parent whose third read of its own
        parent's pid finds it ended. psutil makes its processes by this name too."""

        def __new__(cls, pid: int | None = None) -> Self:
            return faked.get(pid) or super().__new__(cls)

        def ppid(self) -> int:
            if self.pid == os.getppid():
                reads.append(self.pid)
                if len(reads) == 3:
                    raise psutil.NoSuchProcess(self.pid)
            return super().ppid()

    monkeypatch.setattr(psutil, "pids", Mock(side_effect=[[], [42], [42]]))
    monkeypatch.setattr(psutil, "Process", Process)

    with pytest.raises(Refusal) as refused:
        probes_gone.cleared(space, SLUG)
    assert len(reads) == 3
    check_busy_kept(refused.value, remove, space.checkout, probes)


def test_a_probe_named_in_another_letter_case_stays_while_a_process_runs_in_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Review 2, must-fix 1: `lem --repo .../SHOP probe remove` on the checkout `shop`, on a
    volume that does not tell letter case apart; the system gives the process's folder in the
    disk's case. The command's own folder in the probe keeps it too."""
    space = workspace(tmp_path / "shop")
    if not (tmp_path / "SHOP").exists():
        pytest.skip("this volume tells letter case apart: SHOP is another folder")
    probes = three_probes(space)
    shouted = places.workspace(tmp_path / "SHOP")
    remove = Mock(return_value=None)
    monkeypatch.setattr(probes_gone, "by_git", remove)
    monkeypatch.setattr(probes_looked, "caller", frozenset)
    monkeypatch.setattr(psutil, "pids", Mock(return_value=[42]))
    monkeypatch.setattr(psutil, "Process", {42: holder_in(probes[1])}.__getitem__)

    with pytest.raises(Refusal) as refused:
        probes_gone.cleared(shouted, SLUG)
    named = where.worktrees(shouted)
    first, busy, last = (named / one.name for one in probes)
    check_busy_kept(refused.value, remove, shouted.checkout, (first, busy, last))

    remove.reset_mock()
    monkeypatch.setattr(psutil, "pids", Mock(return_value=[]))
    monkeypatch.chdir(probes[1])
    with pytest.raises(Refusal) as inside:
        probes_gone.cleared(shouted, SLUG, probes[1].name)
    assert remove.call_args_list == []
    assert inside.value.code == "probe"
    assert f"lem probe remove {SLUG} --probe {probes[1].name}" in inside.value.fix
