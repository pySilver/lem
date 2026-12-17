"""Refusals of probe removal, with plain folders in place of worktrees.

A removal of a probe by a name that does not stand refuses, and its fix never sends the agent
to the removal of every probe of the task
(`docs/plans/2026-12-13-a-missing-probe-never-suggests-task-wide-removal.md`, criterion 1).

For a busy probe, the refusal comes after Lem tries the other probes, even if a process
ends while Lem reads its name.
"""

import re
from typing import TYPE_CHECKING
from unittest.mock import Mock, call

import psutil
import pytest

from lem.app.tasks import probes_gone, probes_looked, where
from lem.kernel.errors import Refusal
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


def test_a_process_exit_during_the_last_scan_keeps_the_busy_probe_refusal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    space = workspace(tmp_path / "shop")
    first, busy, last = (
        where.worktrees(space) / f"{SLUG}.probe-{n}" for n in (1, 2, 3)
    )
    for probe in (first, busy, last):
        probe.mkdir()
    remove = Mock(return_value=None)
    monkeypatch.setattr(probes_gone, "by_git", remove)

    holder = Mock()
    holder.as_dict.return_value = {
        "pid": 42,
        "name": "worker",
        "cwd": str(busy.resolve()),
        "exe": None,
    }
    ended = Mock()
    ended.as_dict.side_effect = SystemError("proc_cmdline")
    ended.is_running.return_value = False
    processes = {42: holder, 43: ended}
    monkeypatch.setattr(probes_looked, "caller", frozenset)
    monkeypatch.setattr(psutil, "pids", Mock(side_effect=[[], [42], [42, 43]]))
    monkeypatch.setattr(psutil, "Process", processes.__getitem__)

    with pytest.raises(Refusal) as refused:
        probes_gone.cleared(space, SLUG)
    assert remove.call_args_list == [
        call(space.checkout, first),
        call(space.checkout, last),
    ]
    assert refused.value.code == "probe"
    assert busy.name in refused.value.why
    assert "42" in refused.value.why and "worker" in refused.value.why
    assert f"lem probe remove {SLUG} --probe {busy.name}" in refused.value.fix
