"""A read of the base's committed team file that git cannot answer, on real git in a throwaway
repository (`docs/plans/2026-12-11-team-settings-read-from-the-base-or-refused.md`, task 1;
criterion 2): the git port's `show` tells a name or a path that is not there from an object git
cannot read; `lem settings show` and a landing refuse such a read as `settings-base`, with git's
words and the command that repairs it, and never take the checked-out branch's file in its place.

The three inputs: the blob of `main:.lem/settings.toml` gone from `.git/objects`, the tree of
`main:.lem` gone, and a repository git refuses as another owner's, which
`GIT_TEST_ASSUME_DIFFERENT_OWNER=1` makes as git's own tests make it (exit 128).

Which base's file counts (task 2; criterion 1): the base is origin's default branch, never one
a branch's own file names; its file is the newer of the local branch and origin's copy, the
local one when it has commits of its own; with no default of origin, where another branch holds
the team's file, `lem settings show` refuses as `settings-base` with the command that records
the default; and a branch that deletes the file leaves Lem set up, for `lem settings show` and
the rows of `lem doctor` alike.
"""

from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.repo import RealRepo, git_env, run_git, write
from lem.adapters.git_cli import GitCli
from lem.app.landing import branch_checks, checks_step
from lem.app.tasks import where
from lem.cli.doctor.codex_mailbox import NAME as MAILBOX
from lem.cli.doctor.codex_mailbox import mailbox_rows
from lem.cli.doctor.look import Look
from lem.kernel.errors import Refusal
from lem.model.landing.world import Rules
from lem.ports.faults import Unanswered
from unit.landing.worlds import MOMENT, world
from unit.task.spaces import made, refusal, result, workspace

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
# The topics of the cases of criterion 1 (task 2): `main`'s, a merge's on GitHub, and a commit
# of the local `main` that origin does not have.
TOPIC = "a merge never loses a commit"
NEWER = "a landing never skips a check"
MINE = "a release never ships a red run"
SET_HEAD = "git remote set-head origin --auto"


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


def topics(*said: str) -> str:
    """A team's file of `main` that names `said` as its topics."""
    listed = ", ".join(f'"{one}"' for one in said)
    return f"{MAIN}\n[flow]\ntopics = [{listed}]\n"


def own_base(named: str) -> str:
    """The team's file of `fix/x`: `named` as its base, and no topic (criterion 1, step 2)."""
    return f'[branch]\nbase = "{named}"\n\n[flow]\ntopics = []\n'


def commit_on(checkout: Path, files: dict[str, bytes | None], message: str) -> None:
    """Write `files` in `checkout` and commit them on the branch it is on."""
    write(checkout, files)
    run_git(checkout, "add", "--all")
    run_git(checkout, "commit", "--quiet", "--message", message)


def on_fix(repo: RealRepo, files: dict[str, bytes | None]) -> None:
    """The main checkout on a new branch `fix/x` that commits `files`."""
    run_git(repo.checkout, "checkout", "--quiet", "-b", "fix/x")
    commit_on(repo.checkout, files, "fix: x")


def unset(tmp_path: Path, named: str) -> RealRepo:
    """A project made with `git init` and a push, so origin names no default branch; its `main`
    holds the team's file, and the main checkout is on `fix/x`, whose own file names `named`
    as the base, committed and in the working tree (criterion 1, steps 1 and 2)."""
    repo = RealRepo.init(tmp_path / "repo", {TEAM: topics(TOPIC).encode()})
    on_fix(repo, {TEAM: own_base(named).encode()})
    return repo


def stale(tmp_path: Path, newer: str) -> RealRepo:
    """A repository whose origin names `main` its default, and whose local `main` is older than
    a merge on GitHub that wrote `newer` as `main`'s team's file, fetched (criterion 1, step
    5); the main checkout is on its old `main`, clean."""
    repo = RealRepo.init(tmp_path / "repo", {TEAM: topics(TOPIC).encode()})
    run_git(repo.checkout, "remote", "set-head", "origin", "--auto")
    repo.outside_commit("main", {TEAM: newer.encode()})
    run_git(repo.checkout, "fetch", "--quiet", "origin")
    return repo


def topics_read(checkout: Path) -> list[str]:
    """The topics `lem settings show` gives in `checkout`; none where it shows no team's
    settings."""
    shown = result(lem("settings", "show", cwd=checkout))
    settings = shown.get("settings") or {}
    return settings.get("flow", {}).get("topics", [])


@pytest.mark.parametrize("named", ("fix/x", "gh-pages"))
def test_with_no_default_of_origin_the_branchs_own_base_is_refused(
    tmp_path: Path, named: str
) -> None:
    repo = unset(tmp_path, named)
    found = refusal(lem("settings", "show", cwd=repo.checkout))
    assert found["code"] == "settings-base"
    assert SET_HEAD in found["fix"]


def test_once_origin_names_its_default_the_file_of_main_counts_with_refs_in_a_reftable(
    tmp_path: Path,
) -> None:
    repo = unset(tmp_path, "fix/x")
    run_git(repo.checkout, "refs", "migrate", "--ref-format=reftable")
    run_git(repo.checkout, "remote", "set-head", "origin", "--auto")
    assert topics_read(repo.checkout) == [TOPIC]


def test_a_clone_of_the_branch_alone_reads_the_file_of_origins_main(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {TEAM: topics(TOPIC).encode()})
    on_fix(repo, {TEAM: own_base("fix/x").encode()})
    run_git(repo.checkout, "push", "--quiet", "origin", "fix/x")
    clone = tmp_path / "clone"
    run_git(tmp_path, "clone", "--quiet", "-b", "fix/x", str(repo.origin), str(clone))
    assert topics_read(clone) == [TOPIC]


def test_the_newer_copy_of_main_counts_and_the_local_one_when_it_has_commits_of_its_own(
    tmp_path: Path,
) -> None:
    repo = stale(tmp_path, topics(NEWER))
    on_fix(repo, {TEAM: own_base("fix/x").encode()})
    assert topics_read(repo.checkout) == [NEWER]
    run_git(repo.checkout, "checkout", "--quiet", "main")
    commit_on(repo.checkout, {TEAM: topics(MINE).encode()}, "chore: my topic")
    run_git(repo.checkout, "checkout", "--quiet", "fix/x")
    assert topics_read(repo.checkout) == [MINE]


def test_a_clean_checkout_of_an_old_main_reads_origins_copy_and_says_so(
    tmp_path: Path,
) -> None:
    repo = stale(tmp_path, topics(NEWER))
    shown = result(lem("settings", "show", cwd=repo.checkout))
    assert shown["settings"]["flow"]["topics"] == [NEWER]
    assert "origin/main" in (shown.get("notice") or "")


def test_a_bad_value_of_origins_copy_is_fixed_by_a_commit_on_main(
    tmp_path: Path,
) -> None:
    repo = stale(tmp_path, f"{MAIN}\n[flow]\ntopics = 3\n")
    found = refusal(lem("settings", "show", cwd=repo.checkout))
    assert found["code"] == "settings"
    assert "main" in found["fix"]
    assert "origin/main" not in found["fix"]


def deleted(tmp_path: Path, team: str) -> RealRepo:
    """A repository whose origin names `main` its default and whose `main` holds the team's
    file `team`; the main checkout is on `fix/x`, a branch that deletes the file."""
    repo = RealRepo.init(tmp_path / "repo", {TEAM: team.encode()})
    run_git(repo.checkout, "remote", "set-head", "origin", "--auto")
    on_fix(repo, {TEAM: None})
    return repo


def test_a_checked_out_branch_that_deletes_the_file_still_reads_mains(
    tmp_path: Path,
) -> None:
    repo = deleted(tmp_path, topics(TOPIC))
    assert topics_read(repo.checkout) == [TOPIC]


def test_doctor_checks_the_codex_reviewers_mailbox_while_the_branch_deletes_the_file(
    tmp_path: Path,
) -> None:
    team = f'{MAIN}\n[seats]\nreviewer = "codex/gpt-6.2-sol:high"\n'
    repo = deleted(tmp_path, team)
    home = tmp_path / "home"
    (tmp_path / "bin").mkdir()
    environ = {
        "HOME": str(home),
        "XDG_CONFIG_HOME": str(home / ".config"),
        "PATH": str(tmp_path / "bin"),
    }
    rows = mailbox_rows(Look(environ=environ, home=home, folder=repo.checkout))
    assert [(row.name, row.found) for row in rows] == [(MAILBOX, False)]
