"""The row of the skill `plannotator-visual-explainer`, required (criterion 8 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): in no folder Claude Code reads a skill
from, it is missing and names the one install line that brings it there; on a home of its own,
never the owner's, and with no file written."""

from typing import TYPE_CHECKING

import pytest

from lem.cli.doctor.explainer import explainer_row
from lem.cli.doctor.row import reported
from unit.settings.doctor.stage import Stage

if TYPE_CHECKING:
    from pathlib import Path

SKILL = "plannotator-visual-explainer"
ADD = (
    "npx skills add backnotprop/plannotator/apps/skills/extra --global --agent claude-code "
    f"--skill {SKILL} --yes"
)


@pytest.fixture
def stage(tmp_path: Path) -> Stage:
    """A machine of its own for each case."""
    return Stage(tmp_path)


def tree(stage: Stage) -> list[tuple[str, bool]]:
    """Every path under the stage, and whether it is a link."""
    return sorted((str(path), path.is_symlink()) for path in stage.root.rglob("*"))


def test_criterion_8_the_explainer_in_no_folder_is_a_missing_required_row_with_one_line(
    stage: Stage,
) -> None:
    before = tree(stage)
    row = explainer_row(stage.look())
    assert tree(stage) == before
    assert (row.need, row.found, row.detail) == (
        "required",
        False,
        "in no folder Claude Code reads a skill from",
    )
    assert (row.line, row.lines) == (ADD, ())
    assert "~/.agents/skills" in (row.without_it or "")
    assert "~/.claude/skills" in (row.without_it or "")
    assert not reported((row,)).ok
