"""The row of Lem's builder agent on a machine of stand-ins: a builder file in the home is not
Lem's, and a task's worktree finds the project's own builder in the main checkout."""

from typing import TYPE_CHECKING

import pytest

from lem.cli.doctor import agents
from unit.settings.doctor.stage import Stage

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def stage(tmp_path: Path) -> Stage:
    """A machine of its own for each case."""
    return Stage(tmp_path)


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
