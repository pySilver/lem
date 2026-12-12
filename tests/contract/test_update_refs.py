"""A rebase under the developer's `rebase.updateRefs = true` moves no branch but the task's
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 4; criterion 13,
decisions 31 and 32), on real git in a throwaway repository: with that setting on, git's plain
rebase moves every other branch that points into the commits it replays (git 2.55.0, the probe
of 2026-12-11). Lem's own landing rebase (`Rewrite.rebase`) leaves a second branch where it
was; the reach hook asks git for the setting in the command's place and refuses a rebase or a
pull that would move one, and with the setting off a rebase of the task's own branch goes
through. The hook's other cases are unit cases (`tests/unit/hooks/test_reach.py`)."""

from typing import TYPE_CHECKING

from fakes.records import record
from fakes.repo import RealRepo, git_env, run_git, write
from lem.adapters import git_cli
from lem.ports.place import Place
from lem.store import tasks
from unit.hooks.reach_world import (
    BRANCH,
    BUILDER,
    SLUG,
    Session,
    answered,
    bash,
    decision,
    reason,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

UPDATE_REFS = "[rebase]\n\tupdateRefs = true\n"


def replayed(folder: Path) -> tuple[RealRepo, Path]:
    """A repository whose task branch has three commits over `main`, a second branch of the
    developer's at the middle one, and origin's `main` one commit on; the task's worktree."""
    repo = RealRepo.init(folder / "repo", {"README.md": b"The shop.\n"})
    tree = repo.checkout / ".lem" / "worktrees" / SLUG
    run_git(
        repo.checkout, "worktree", "add", "--quiet", "-b", BRANCH, str(tree), "main"
    )
    for number in (1, 2, 3):
        write(tree, {f"note-{number}.md": f"note {number}\n".encode()})
        run_git(tree, "add", "--all")
        run_git(tree, "commit", "--quiet", "--message", f"the note {number}")
        if number == 2:
            run_git(tree, "branch", "before-review")
    repo.outside_commit("main", {"LICENSE": b"MIT\n"})
    run_git(tree, "fetch", "--quiet", "origin")
    return repo, tree


def test_lems_own_rebase_moves_no_second_branch_under_update_refs(
    tmp_path: Path,
) -> None:
    repo, tree = replayed(tmp_path)
    second = run_git(repo.checkout, "rev-parse", "before-review")
    settings = tmp_path / "gitconfig"
    settings.write_text(UPDATE_REFS)
    environ = {**git_env(), "GIT_CONFIG_GLOBAL": str(settings)}
    git = git_cli.bind(Place(checkout=repo.checkout, home=tmp_path, environ=environ))
    made = git.rebase(tree, "origin/main", reapply=False)
    assert made == run_git(tree, "rev-parse", "HEAD")
    assert run_git(tree, "rev-parse", "HEAD^^^") == run_git(
        tree, "rev-parse", "origin/main"
    )
    assert run_git(repo.checkout, "rev-parse", "before-review") == second


def test_criterion_13_the_hook_refuses_a_rebase_or_pull_that_moves_a_second_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo, tree = replayed(tmp_path)
    space = workspace(repo.checkout, "")
    tasks.create(space.state, record(SLUG, status="building", branch=BRANCH))
    home = tmp_path / "home"
    home.mkdir()
    made = Session(main=repo.checkout, home=home)
    settings = home / "gitconfig"
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(settings))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    settings.write_text(UPDATE_REFS)
    refused = (
        (f"git -C {tree} rebase origin/main", repo.checkout, "--no-update-refs"),
        ("git rebase origin/main", tree, "--no-update-refs"),
        (f"git -C {tree} pull --rebase origin main", repo.checkout, "git fetch origin"),
        (f"git -C {tree} pull", repo.checkout, "git fetch origin"),
    )
    for command, cwd, fix in refused:
        shown = answered(monkeypatch, made, bash(command, cwd, BUILDER))
        assert decision(shown) == "deny", (command, shown)
        assert fix in reason(shown), (command, shown)
    passed = (
        f"git -C {tree} rebase --no-update-refs origin/main",
        f"git -C {tree} pull --no-rebase origin main",
    )
    for command in passed:
        shown = answered(monkeypatch, made, bash(command, repo.checkout, BUILDER))
        assert decision(shown) != "deny", (command, shown)
    settings.write_text("")
    plain = bash(f"git -C {tree} rebase origin/main", repo.checkout, BUILDER)
    assert decision(answered(monkeypatch, made, plain)) != "deny"
    run_git(tree, "config", "rebase.updateRefs", "true")
    assert decision(answered(monkeypatch, made, plain)) == "deny"
