"""The rules a landing reads carry the built files of the base's settings, never a line a task's
branch adds (criterion 4 of `docs/plans/2026-11-30-built-file-conflict-runs-its-build.md`)."""

from typing import TYPE_CHECKING

from fakes.repo import RealRepo, run_git
from lem.app.landing import world as landing_world
from lem.store import places
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

TEAM = ".lem/settings.toml"
BASE = "[branch]\nbase = 'main'\n[built]\n'dist/app.js' = 'npm run build'\n"
BRANCH = f"{BASE}'dist/other.js' = 'touch src/app.js'\n"


def test_the_rules_carry_the_built_files_of_the_settings(tmp_path: Path) -> None:
    found = landing_world.rules(workspace(tmp_path, BASE))
    assert found.built == {"dist/app.js": "npm run build"}


def test_the_rules_carry_no_built_file_when_the_settings_name_none(
    tmp_path: Path,
) -> None:
    assert landing_world.rules(workspace(tmp_path)).built == {}


def test_a_built_line_of_the_tasks_branch_reaches_no_rule(tmp_path: Path) -> None:
    repo = RealRepo.init(tmp_path / "repo", {TEAM: BASE.encode()})
    worktree = tmp_path / "task"
    run_git(repo.checkout, "worktree", "add", "--quiet", "-b", "task", str(worktree))
    (worktree / TEAM).write_text(BRANCH)
    run_git(worktree, "commit", "--quiet", "--all", "--message", "a built line")
    places.state_of(repo.checkout)
    found = landing_world.rules(places.workspace(repo.checkout))
    assert found.built == {"dist/app.js": "npm run build"}
