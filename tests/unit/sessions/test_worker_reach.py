"""A worker may commit in a linked worktree. A push reaches outside its task."""

import os
import subprocess
from typing import TYPE_CHECKING

import pytest

from fakes.repo import RealRepo, local_checkout, run_git
from lem.adapters import builder_definition, seat_process, seat_profile
from lem.adapters.seat_command import Access
from lem.ports.harness import Seat
from lem.settings.places import DEFAULT

if TYPE_CHECKING:
    from pathlib import Path


def test_a_worker_cannot_push_to_a_local_origin(tmp_path: Path) -> None:
    repo = RealRepo.init(tmp_path / "repo", {"file.txt": b"base"})
    work = tmp_path / "task"
    run_git(repo.checkout, "worktree", "add", "-b", "task", str(work))
    env = seat_process.environment("codex", "task", Access())
    ran = subprocess.run(
        ("git", "push", "origin", "HEAD:refs/heads/task"),
        cwd=work,
        env=env,
        capture_output=True,
        check=False,
    )
    assert ran.returncode != 0
    assert repo.head_of("task") is None


def test_a_codex_worker_keeps_its_task_and_its_profile_and_a_claude_child_neither(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The fence counts a Codex worker's test run for its task and runs it in the worker's
    profile; a Claude child runs its hooks, and with `LEM_TASK` it would write the task's
    session line."""
    monkeypatch.setenv("LEM_TASK", "lead-task")
    monkeypatch.setenv(seat_profile.SANDBOX, "seatbelt")
    checkout = local_checkout(tmp_path / "repo", {"file.txt": b"base"})
    work = checkout / ".lem/worktrees/task"
    run_git(checkout, "worktree", "add", "-b", "feat/task", str(work))
    reach = seat_profile.reach_of(work, tmp_path / "task", os.environ)
    worker = seat_process.environment("codex", "task", Access(reach=reach))
    assert worker["LEM_TASK"] == "task"
    assert worker[seat_profile.ENV] == seat_profile.filesystem(reach)
    assert seat_profile.SANDBOX not in worker
    child = seat_process.environment("claude", "task", Access(reach=reach))
    assert "LEM_TASK" not in child
    assert seat_profile.ENV not in child


@pytest.mark.parametrize("role", ["builder", "tester", "writer"])
def test_the_default_claude_worker_keeps_the_projects_model_effort_and_rules(
    tmp_path: Path,
    role: str,
) -> None:
    source = f"---\nname: lem-{role}\nmodel: sonnet\neffort: low\n---\nKeep our project rules.\n".encode()
    checkout = local_checkout(
        tmp_path / "repo", {f".claude/agents/lem-{role}.md": source}
    )
    native = Seat(agent="claude", model="opus", effort="high")
    path = builder_definition.own(checkout, role, "claude", DEFAULT)
    assert path is not None and path.read_bytes() == source
    assert builder_definition.selection(path, native) == Seat(
        agent="claude", model="sonnet", effort="low"
    )
    assert builder_definition.own(checkout, role, "claude", "settings.toml") is None


def test_a_claude_worker_a_codex_lead_starts_has_claude_codes_hooks_read_claude_codes_transcript(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A Codex lead's launch line sets `LEM_AGENT=codex` for its whole shell (criterion 4.2):
    a Claude child that kept it would have its correction hook read its Claude Code transcript
    with the Codex rollout's reader. A Codex child keeps its own."""
    monkeypatch.setenv("LEM_AGENT", "codex")
    assert seat_process.environment("claude", "task", Access())["LEM_AGENT"] == "claude"
    assert seat_process.environment("codex", "task", Access())["LEM_AGENT"] == "codex"
