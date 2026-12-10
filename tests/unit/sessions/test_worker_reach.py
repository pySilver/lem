"""A worker may commit in a linked worktree. A push reaches outside its task."""

import subprocess
from typing import TYPE_CHECKING

import pytest

from fakes.repo import RealRepo, run_git
from lem.adapters import builder_definition, seat_process
from lem.ports.harness import Seat
from lem.settings.places import DEFAULT

if TYPE_CHECKING:
    from pathlib import Path


def test_a_worker_cannot_push_to_a_local_origin(tmp_path: Path) -> None:
    repo = RealRepo.init(tmp_path / "repo", {"file.txt": b"base"})
    work = tmp_path / "task"
    run_git(repo.checkout, "worktree", "add", "-b", "task", str(work))
    env = seat_process.environment("codex")
    ran = subprocess.run(
        ("git", "push", "origin", "HEAD:refs/heads/task"),
        cwd=work,
        env=env,
        capture_output=True,
        check=False,
    )
    assert ran.returncode != 0
    assert repo.head_of("task") is None


@pytest.mark.parametrize("role", ["builder", "tester", "writer"])
def test_the_default_claude_worker_keeps_the_projects_model_effort_and_rules(
    tmp_path: Path,
    role: str,
) -> None:
    source = f"---\nname: lem-{role}\nmodel: sonnet\neffort: low\n---\nKeep our project rules.\n".encode()
    repo = RealRepo.init(tmp_path / "repo", {f".claude/agents/lem-{role}.md": source})
    native = Seat(agent="claude", model="opus", effort="high")
    path = builder_definition.own(repo.checkout, role, "claude", DEFAULT)
    assert path is not None and path.read_bytes() == source
    assert builder_definition.selection(path, native) == Seat(
        agent="claude", model="sonnet", effort="low"
    )
    assert (
        builder_definition.own(repo.checkout, role, "claude", "settings.toml") is None
    )
