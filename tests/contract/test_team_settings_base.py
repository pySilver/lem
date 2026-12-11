"""A read of the base's committed team file that git cannot answer, on real git in a throwaway
repository (`docs/plans/2026-12-11-team-settings-read-from-the-base-or-refused.md`, task 1;
criterion 2): the git port's `show` tells a name or a path that is not there from an object git
cannot read; `lem settings show` and a landing refuse such a read as `settings-base`, with git's
words and the command that repairs it, and never take the checked-out branch's file in its place.

The three inputs: the blob of `main:.lem/settings.toml` gone from `.git/objects`, the tree of
`main:.lem` gone, and a repository git refuses as another owner's, which
`GIT_TEST_ASSUME_DIFFERENT_OWNER=1` makes as git's own tests make it (exit 128).
"""

from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.repo import RealRepo, git_env, run_git, write
from lem.adapters.git_cli import GitCli
from lem.app.landing import branch_checks, checks_step
from lem.app.tasks import where
from lem.kernel.errors import Refusal
from lem.model.landing.world import Rules
from lem.ports.faults import Unanswered
from unit.landing.worlds import MOMENT, world
from unit.task.spaces import made, refusal, workspace

if TYPE_CHECKING:
    from pathlib import Path

TEAM = ".lem/settings.toml"
MAIN = '[branch]\nbase = "main"\n'
SLUG = "fix-the-login"
OTHER_OWNER = "GIT_TEST_ASSUME_DIFFERENT_OWNER"
LOST = ("blob", "tree")
REFETCH = "git fetch --refetch origin"
FSCK = "git fsck --full"
NEVER_PUSHED = "never pushed"
OWNERSHIP = "fatal: detected dubious ownership in repository"


def ours(tmp_path: Path, mark: Path) -> RealRepo:
    """A repository whose `main` holds the team's file on origin, with origin's default branch
    recorded, and whose main checkout is on `fix/x`, a branch whose own file names no topic and
    a command of the checks that leaves `mark` when it runs, committed and in the working tree
    (criterion 2, step 1)."""
    repo = RealRepo.init(
        tmp_path / "repo", {TEAM: MAIN.encode(), "login.py": b"x = 1\n"}
    )
    run_git(repo.checkout, "remote", "set-head", "origin", "--auto")
    run_git(repo.checkout, "checkout", "--quiet", "-b", "fix/x")
    write(repo.checkout, {TEAM: own_of(mark).encode()})
    run_git(repo.checkout, "commit", "--quiet", "--all", "--message", "fix: x")
    return repo


def own_of(mark: Path) -> str:
    """The team's file of `fix/x`: no topic, and a command of the checks that leaves `mark`."""
    return f'{MAIN}\n[flow]\ntopics = []\n\n[checks]\ncommands = ["touch {mark}"]\n'


def lose(checkout: Path, rev: str) -> str:
    """Remove the object `rev` names from the loose objects of `checkout`; its id."""
    found = run_git(checkout, "rev-parse", rev)
    (checkout / ".git" / "objects" / found[:2] / found[2:]).unlink()
    return found


def lost(checkout: Path, kind: str) -> None:
    """The blob of `main`'s team file, or the tree that holds it, gone (criterion 2, step 2)."""
    lose(checkout, f"main:{TEAM}" if kind == "blob" else "main:.lem")


def test_show_gives_none_only_for_a_name_or_a_path_that_is_not_there(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {TEAM: MAIN.encode()})
    git = GitCli(environ=git_env())
    assert git.show(repo.checkout, "refs/heads/main", TEAM) == MAIN.encode()
    assert git.show(repo.checkout, "refs/heads/gh-pages", TEAM) is None
    assert git.show(repo.checkout, "refs/heads/main", ".lem/local.toml") is None
    assert git.show(repo.checkout, "refs/heads/main", "docs/none.md") is None


@pytest.mark.parametrize("kind", LOST)
def test_show_raises_for_an_object_git_cannot_read(tmp_path: Path, kind: str) -> None:
    repo = RealRepo.init(tmp_path / "repo", {TEAM: MAIN.encode()})
    lost(repo.checkout, kind)
    with pytest.raises(Unanswered):
        GitCli(environ=git_env()).show(repo.checkout, "refs/heads/main", TEAM)


def test_show_raises_with_gits_fault_and_its_repair_for_another_owners_repository(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {TEAM: MAIN.encode()})
    git = GitCli(environ={**git_env(), OTHER_OWNER: "1"})
    with pytest.raises(Unanswered) as error:
        git.show(repo.checkout, "refs/heads/main", TEAM)
    assert error.value.said.startswith(OWNERSHIP)
    assert error.value.said.endswith(
        f"git config --global --add safe.directory {repo.checkout.resolve()}"
    )


@pytest.mark.parametrize("kind", LOST)
def test_settings_show_refuses_a_lost_object_of_the_bases_file_with_a_refetch(
    tmp_path: Path, kind: str
) -> None:
    repo = ours(tmp_path, tmp_path / "ran")
    lost(repo.checkout, kind)
    found = refusal(lem("settings", "show", cwd=repo.checkout))
    assert found["code"] == "settings-base"
    assert "as main has it committed" in found["why"]
    assert ("bad file" if kind == "blob" else "Could not read") in found["why"]
    assert REFETCH in found["fix"]
    assert NEVER_PUSHED in found["fix"]
    assert FSCK in found["fix"]


def test_settings_show_refuses_another_owners_repository_with_gits_own_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = ours(tmp_path, tmp_path / "ran")
    monkeypatch.setenv(OTHER_OWNER, "1")
    found = refusal(lem("settings", "show", cwd=repo.checkout))
    assert found["code"] == "settings-base"
    assert OWNERSHIP in found["why"]
    assert "git config --global --add safe.directory" in found["fix"]
    assert REFETCH not in found["fix"]


@pytest.mark.parametrize("kind", (*LOST, "owner"))
def test_a_landing_stops_on_the_same_fault_and_runs_no_command_of_the_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    mark = tmp_path / "ran"
    repo = ours(tmp_path, mark)
    space = workspace(repo.checkout, own_of(mark))
    made(space, SLUG)
    if kind == "owner":
        monkeypatch.setenv(OTHER_OWNER, "1")
    else:
        lost(repo.checkout, kind)
    with pytest.raises(Refusal) as error:
        checks_step.run(repo.checkout, SLUG)
    assert error.value.code == "settings-base"
    assert "as main has it committed" in error.value.why
    said = OWNERSHIP if kind == "owner" else REFETCH
    assert said in (error.value.why if kind == "owner" else error.value.fix)
    assert not mark.exists()


def test_the_landing_refuses_a_lost_file_of_origins_base_when_the_branch_brings_commands(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {TEAM: MAIN.encode()})
    space = workspace(repo.checkout, MAIN)
    path = where.worktree(space, SLUG)
    run_git(
        repo.checkout, "worktree", "add", "--quiet", "-b", "fix/x", str(path), "main"
    )
    write(path, {TEAM: f'{MAIN}\n[checks]\ncommands = ["true"]\n'.encode()})
    run_git(path, "commit", "--quiet", "--all", "--message", "fix: x")
    tip = run_git(path, "rev-parse", "HEAD")
    base = run_git(repo.checkout, "rev-parse", "refs/remotes/origin/main")
    lose(repo.checkout, f"{base}:{TEAM}")
    seen = world(rules=Rules(base="main"), tip=tip, base=base, now=MOMENT)
    with pytest.raises(Refusal) as error:
        branch_checks.gathered(GitCli(environ=git_env()), path, seen)
    assert error.value.code == "settings-base"
    assert "as origin/main has it committed" in error.value.why
    assert "bad file" in error.value.why
    assert REFETCH in error.value.fix
    assert NEVER_PUSHED not in error.value.fix
