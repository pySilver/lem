"""A task's branch that is taken already, on real git: the open refuses a local branch that no
open task holds (criterion 1) and a branch an open task holds, named, also when origin has it
(criterion 2); the cut of a task with no branch on record makes its branch with git's create-only
step, so a head made after the open is refused there too, and a head the record names is taken
as it is."""

from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.repo import RealRepo, git_env, run_git
from lem.adapters import git_cli
from lem.ports.faults import Unanswered
from lem.ports.place import Place
from lem.records.task import Shape
from unit.task.spaces import made, read, refusal, result, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.store.places import Workspace

SHAPE = Shape(type="feat", why="a new note", track="small")


def real(tmp_path: Path) -> tuple[RealRepo, Workspace]:
    """A workspace over a real repository with an origin."""
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"one\n"})
    return repo, workspace(repo.checkout)


def own_branch(repo: RealRepo, branch: str) -> str:
    """The developer's local `branch` with two commits origin does not have; its tip."""
    run_git(repo.checkout, "checkout", "--quiet", "-b", branch)
    run_git(repo.checkout, "commit", "--quiet", "--allow-empty", "-m", "dates: first")
    run_git(repo.checkout, "commit", "--quiet", "--allow-empty", "-m", "dates: second")
    run_git(repo.checkout, "checkout", "--quiet", "main")
    return run_git(repo.checkout, "rev-parse", f"refs/heads/{branch}")


def test_a_local_branch_no_task_holds_refuses_the_open_and_keeps_its_commits(
    tmp_path: Path,
) -> None:
    """Criterion 1: his `fix/report-dates` with two unpushed commits is never a task's."""
    repo, where = real(tmp_path)
    second = own_branch(repo, "fix/report-dates")

    ran = lem(
        "task", "open", "report-dates", "--ask", "fix the dates", cwd=repo.checkout
    )

    refused = refusal(ran)
    assert refused["code"] == "branch-taken"
    assert "fix/report-dates" in refused["why"]
    assert "add a word to the task's name" in refused["fix"]
    assert "--branch" in refused["fix"]
    assert not (where.state / "tasks" / "report-dates" / "task.json").exists()
    assert run_git(repo.checkout, "rev-parse", "refs/heads/fix/report-dates") == second


def test_a_branch_an_open_task_holds_is_refused_with_the_task_named(
    tmp_path: Path,
) -> None:
    """Criterion 2: `gift-note` holds `feat/gift-note`, which origin has too."""
    repo, where = real(tmp_path)
    repo.outside_commit("feat/gift-note", {"NOTE.md": b"note\n"})
    made(where, "gift-note", status="building", branch="feat/gift-note")

    ran = lem(
        "task",
        "open",
        "gift-note-twice",
        "--ask",
        "add a gift note",
        "--branch",
        "feat/gift-note",
        cwd=repo.checkout,
    )

    refused = refusal(ran)
    assert refused["code"] == "branch-taken"
    assert "gift-note holds feat/gift-note" in refused["why"]
    assert "no task here holds" not in refused["why"]
    assert not (where.state / "tasks" / "gift-note-twice").exists()


def test_a_task_with_no_branch_yet_holds_the_branch_of_its_type_only(
    tmp_path: Path,
) -> None:
    """Criterion 2: a task read as `docs` holds `docs/gift-note`, not `feat/gift-note`; a
    task with no type yet holds every TYPE/SLUG."""
    repo, where = real(tmp_path)
    docs = Shape(type="docs", why="a note", track="small")
    made(where, "gift-note", status="building", shape=docs)
    made(where, "report-dates", status="shaping")

    other = ("--ask", "add a gift note", "--branch")
    feat = lem("task", "open", "other", *other, "feat/gift-note", cwd=repo.checkout)
    held = lem("task", "open", "second", *other, "docs/gift-note", cwd=repo.checkout)
    untyped = lem(
        "task", "open", "third", *other, "perf/report-dates", cwd=repo.checkout
    )

    assert result(feat)["status"] == "shaping"
    assert "gift-note holds docs/gift-note" in refusal(held)["why"]
    assert "report-dates holds perf/report-dates" in refusal(untyped)["why"]


def test_the_cut_of_a_task_with_no_branch_on_record_refuses_a_local_head(
    tmp_path: Path,
) -> None:
    """Criterion 1 at the cut: a head of the task's name made after the open is refused by
    git's create-only step; no worktree, no branch on the record, the head kept."""
    repo, where = real(tmp_path)
    made(where, "gift-note", status="building", shape=SHAPE)
    second = own_branch(repo, "feat/gift-note")

    ran = lem("task", "worktree", "gift-note", cwd=repo.checkout)

    refused = refusal(ran)
    assert refused["code"] == "branch-taken"
    assert "feat/gift-note" in refused["why"]
    assert not (where.lem / "worktrees" / "gift-note").exists()
    assert read(where, "gift-note").task.branch is None
    assert run_git(repo.checkout, "rev-parse", "refs/heads/feat/gift-note") == second


def test_the_cut_takes_the_local_head_the_record_names_as_it_is(
    tmp_path: Path,
) -> None:
    """A head the task's record names (an earlier cut, a resume, `--branch` at the open) is
    the task's own: the cut attaches it with its commits."""
    repo, where = real(tmp_path)
    made(where, "gift-note", status="building", shape=SHAPE, branch="feat/gift-note")
    second = own_branch(repo, "feat/gift-note")

    made_tree = result(lem("task", "worktree", "gift-note", cwd=repo.checkout))

    path = where.lem / "worktrees" / "gift-note"
    assert (made_tree["made"], made_tree["branch"]) == (True, "feat/gift-note")
    assert run_git(path, "rev-parse", "HEAD") == second


def test_a_failed_checkout_of_the_branch_the_cut_made_is_no_refusal_of_his_work(
    tmp_path: Path,
) -> None:
    """`-b` makes the branch before the checkout: when a later step fails (here a
    post-checkout hook), the branch is Lem's own, and the cut gives git's words as a fault,
    never the refusal that calls the branch the owner's own work."""
    repo, _ = real(tmp_path)
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    hook = hooks / "post-checkout"
    hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
    hook.chmod(0o755)
    run_git(repo.checkout, "config", "core.hooksPath", str(hooks))
    git = git_cli.bind(Place(checkout=repo.checkout, home=tmp_path, environ=git_env()))

    with pytest.raises(Unanswered):
        git.worktree_add(
            repo.checkout, tmp_path / "gift-note", "feat/gift-note", "main"
        )
