"""A removal of a probe by a name that does not stand refuses, and its fix never sends the agent
to the removal of every probe of the task
(`docs/plans/2026-12-13-a-missing-probe-never-suggests-task-wide-removal.md`, criterion 1).

Builder A's idle probe is a stand-in: a plain folder `export-notes.probe-1` in the folder of the
worktrees, which is all `standing` reads. The refusal comes before git, so no worktree is made.
"""

import re
from typing import TYPE_CHECKING

import pytest

from lem.app.tasks import probes_gone, where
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
