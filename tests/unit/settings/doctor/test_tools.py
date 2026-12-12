"""The rows of the agents and the skills on a machine of stand-ins: no row for agdoc nor a task
picker, a builder file in the home is not Lem's, and a task's worktree finds the project's own
builder in the main checkout; and the row of cronn, which is optional, for the night and the
retro."""

import json
from typing import TYPE_CHECKING

import pytest

from lem.cli.doctor import agents
from lem.cli.doctor.browser import CHROME
from lem.cli.doctor.row import reported
from lem.cli.doctor.rows import gathered
from lem.cli.doctor.tools import cronn_row
from unit.settings.doctor.stage import Stage, script

if TYPE_CHECKING:
    from pathlib import Path

# Every program a machine that runs Lem has, but git.
TOOLS = (
    "revmux",
    "agtermctl",
    "gh",
    "plannotator-tui",
    "codex",
    "claude",
    "mailbox-chat.py",
    "cronn",
)
SKILLS = (
    "revmux",
    "agterm",
    "agdoc",
    "backlog",
    "mailbox-chat",
    "plannotator-visual-explainer",
)


@pytest.fixture
def stage(tmp_path: Path) -> Stage:
    """A machine of its own for each case."""
    return Stage(tmp_path)


def furnished(stage: Stage) -> Stage:
    """Every tool, Plannotator with its Inbox, every skill in the home, and Lem's builder,
    tester and writer from a plugin for the user."""
    for name in TOOLS:
        stage.tool(name)
    stage.plannotator()
    for name in SKILLS:
        stage.write(f"home/.claude/skills/{name}/SKILL.md", "x")
    script(stage.apps / CHROME, "Google Chrome 157.0.8103.51")
    stage.mailbox_settings()
    stage.plugins(
        {
            "plugins": {
                "lem@lem": [{"scope": "user", "installPath": str(stage.lem_plugin())}]
            }
        }
    )
    return stage


def test_criterion_10_no_row_for_agdoc_nor_the_task_picker_on_a_machine_that_has_both(
    stage: Stage,
) -> None:
    """agdoc's skill is in the home and agterm is on PATH: `lem doctor` names neither agdoc nor
    a task picker."""
    rows = [row.name for row in gathered(furnished(stage).look())]
    assert "agterm skill" in rows
    assert [name for name in rows if "agdoc" in name or "picker" in name] == []


def test_claude_code_without_the_builder_fails_and_a_builder_file_in_the_home_is_not_lems(
    stage: Stage,
) -> None:
    stage.tool("claude", "2.1.330 (Claude Code)")
    stage.write("home/.claude/agents/lem-builder.md", "x")
    rows = agents.claude_rows(stage.look())
    builder = rows[1]
    assert (builder.name, builder.need, builder.found) == (
        "lem-builder agent",
        "required",
        False,
    )
    assert "claude plugin install lem@lem --scope project" in (builder.without_it or "")


def test_a_tasks_worktree_finds_the_projects_own_builder_in_the_main_checkout(
    stage: Stage,
) -> None:
    stage.tool("claude")
    checkout = stage.repository()
    stage.write("repo/.claude/agents/lem-builder.md", "x")
    tree = stage.worktree(checkout, "gift-note")
    row = agents.claude_rows(stage.look(tree))[1]
    assert row.found
    assert row.detail == str(
        checkout.resolve() / ".claude" / "agents" / "lem-builder.md"
    )
    assert "claude plugin install lem@lem" in (row.without_it or "")
    assert "setup" not in (row.without_it or "")


def test_cronn_is_optional_for_the_night_and_the_retro_and_names_its_formula(
    stage: Stage,
) -> None:
    absent = cronn_row(stage.look())
    assert (absent.need, absent.found, absent.running) == ("optional", False, False)
    assert reported((absent,)).ok is True
    assert "scheduled night and retro" in absent.used_for
    said = absent.without_it or ""
    assert "`/lem night`" in said
    assert "`/lem retro`" in said
    assert "`brew install umputun/apps/cronn`" in said
    assert "https://cronn.umputun.dev" in said
    assert (absent.formula, absent.guide) == (
        "umputun/apps/cronn",
        "https://cronn.umputun.dev",
    )
    assert "free hour" not in json.dumps([absent.used_for, absent.without_it])
