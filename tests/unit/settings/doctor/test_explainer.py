"""The row of the skill `plannotator-visual-explainer`, required (criterion 8 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): where Claude Code finds it, and the link
or the one install line that brings it there; each on a home of its own, never the owner's, and
with no file written."""

import json
from typing import TYPE_CHECKING

import pytest

from lem.cli.doctor.explainer import explainer_row
from lem.cli.doctor.row import reported
from unit.settings.doctor.stage import Stage

if TYPE_CHECKING:
    from pathlib import Path

SKILL = "plannotator-visual-explainer"
LINK = f"ln -s ~/.agents/skills/{SKILL} ~/.claude/skills/{SKILL}"
UNLINK = f"rm ~/.claude/skills/{SKILL}"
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


def test_the_explainer_only_in_the_shared_folder_names_the_link_and_its_removal(
    stage: Stage,
) -> None:
    stage.write(f"home/.agents/skills/{SKILL}/SKILL.md", "x")
    before = tree(stage)
    row = explainer_row(stage.look())
    assert tree(stage) == before
    assert (row.name, row.need, row.found) == (f"{SKILL} skill", "required", False)
    assert row.detail == (
        f"only in ~/.agents/skills/{SKILL}, where Claude Code does not read a skill"
    )
    assert (row.line, row.lines) == (LINK, (LINK, UNLINK))
    assert (
        row.used_for == "the explainer page of each approval and of each pull request"
    )
    assert not reported((row,)).ok
    link = stage.home / ".claude" / "skills" / SKILL
    link.parent.mkdir(parents=True)
    link.symlink_to(stage.home / ".agents" / "skills" / SKILL)
    assert explainer_row(stage.look()).found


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


def test_the_explainer_counts_in_claude_codes_own_folder_and_follows_claude_config_dir(
    stage: Stage,
) -> None:
    stage.write(f"home/.claude/skills/{SKILL}/SKILL.md", "x")
    row = explainer_row(stage.look())
    assert (row.found, row.detail) == (
        True,
        str(stage.home / ".claude" / "skills" / SKILL),
    )
    other = stage.root / "claude-config"
    assert not explainer_row(stage.look(CLAUDE_CONFIG_DIR=str(other))).found
    stage.write(f"claude-config/skills/{SKILL}/SKILL.md", "x")
    moved = explainer_row(stage.look(CLAUDE_CONFIG_DIR=str(other)))
    assert (moved.found, moved.detail) == (True, str(other / "skills" / SKILL))


def test_the_explainer_counts_in_the_repositorys_own_skills_folder(
    stage: Stage,
) -> None:
    checkout = stage.repository()
    stage.write(f"repo/.claude/skills/{SKILL}/SKILL.md", "x")
    row = explainer_row(stage.look(checkout))
    assert (row.found, row.detail) == (
        True,
        str(checkout.resolve() / ".claude" / "skills" / SKILL),
    )
    assert not explainer_row(stage.look()).found


def test_the_explainer_counts_in_a_plugin_that_is_on_and_not_in_one_that_is_off(
    stage: Stage,
) -> None:
    folder = stage.write(f"cache/extras/skills/{SKILL}/SKILL.md", "x").parents[2]
    stage.plugins(
        {
            "plugins": {
                "extras@plannotator": [{"scope": "user", "installPath": str(folder)}]
            }
        }
    )
    row = explainer_row(stage.look())
    assert (row.found, row.detail) == (True, "the plugin extras@plannotator")
    stage.write(
        "home/.claude/settings.json",
        json.dumps({"enabledPlugins": {"extras@plannotator": False}}),
    )
    off = explainer_row(stage.look())
    assert off.found is False
    assert off.detail == (
        "in no folder Claude Code reads a skill from; the plugin extras@plannotator "
        "carries it, and the settings turn it off here"
    )
    assert off.line == ADD
