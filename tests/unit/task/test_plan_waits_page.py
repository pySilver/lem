"""A plan's wait needs no page (task 2 of
`docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`, criterion 4): `lem task
plan-waits SLUG --summary FILE` with no `--explainer` holds the planned task for the owner's read
of its plan, a hold that names no page, whether the skill that makes a page is installed or not.
"""

from typing import TYPE_CHECKING

import pytest

from fakes.records import record
from lem.app.tasks import plan_read, plan_summary
from lem.records.holds import OwnerHold
from lem.records.work import Plan
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "gift-notes"
SUMMARY = """The export gets the gift note of each order. Two tasks; no full review.
"""
SKILL = ".claude/skills/plannotator-visual-explainer/SKILL.md"


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> places.Workspace:
    """A checkout with Lem set up and a planned task whose plan is on record, and a home of the
    case's own, where Claude Code reads no skill."""
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "home" / ".claude"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    checkout = tmp_path / "shop"
    (checkout / ".git").mkdir(parents=True)
    (checkout / ".lem").mkdir()
    places.state_of(checkout)
    plan = Plan(path=f"docs/plans/2026-12-12-{SLUG}.md", tasks=2)
    tasks.create(checkout / places.STATE, record(SLUG, status="planned", plan=plan))
    return places.workspace(checkout)


@pytest.mark.parametrize("skill", [True, False], ids=["skill", "no-skill"])
def test_criterion_4_a_plan_waits_for_the_owner_with_no_explainer(
    workspace: places.Workspace, tmp_path: Path, *, skill: bool
) -> None:
    if skill:
        installed = workspace.checkout / SKILL
        installed.parent.mkdir(parents=True)
        installed.write_text("---\nname: plannotator-visual-explainer\n---\n")
    summary = tmp_path / "plan-summary.md"
    summary.write_text(SUMMARY, encoding="utf-8")
    waits = plan_read.waits(workspace, SLUG, summary, None)
    assert waits.blocked is False
    hold = tasks.read(workspace.state, SLUG).task.hold
    assert isinstance(hold, OwnerHold)
    assert (hold.on, hold.explainer, hold.place) == ("plan", None, "inbox")
    assert waits.hold == hold
    copied = places.task_folder(workspace.state, SLUG) / plan_summary.SUMMARY
    assert copied.read_text(encoding="utf-8") == SUMMARY
