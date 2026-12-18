"""A read of the base's committed team file that git cannot answer, on real git in a throwaway
repository (`docs/plans/2026-12-11-team-settings-read-from-the-base-or-refused.md`, task 1;
criterion 2): a landing refuses such a read as `settings-base`, with git's words and the command
that repairs it, runs no command of the branch, and never takes the checked-out branch's file in
its place.

The three inputs: the blob of `main:.lem/settings.toml` gone from `.git/objects`, the tree of
`main:.lem` gone, and a repository git refuses as another owner's, which
`GIT_TEST_ASSUME_DIFFERENT_OWNER=1` makes as git's own tests make it (exit 128).

Which base's file counts (task 2; criterion 1): the base is origin's default branch, never one
a branch's own file names; its file is the newer of the local branch and origin's copy, the
local one when it has commits of its own, and origin's in a clone of the branch alone; with no
default of origin, where another branch holds the team's file, `lem settings show` refuses as
`settings-base` with the command that records the default; and a branch that deletes the file
still reads the file of `main`.

The board reads the same file (`docs/plans/2026-12-12-lighter-board-server.md`, criterion 3,
decision 9): a settings commit that reaches only origin's copy of the base, by a fetch, with no
local branch moved, is in the settings of the board server's next kept tick.
"""

from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.repo import RealRepo, git_env, run_git, write
from fakes.terminal import FakeTerminal
from lem.adapters.git_cli import GitCli
from lem.app import wiring
from lem.app.landing import branch_checks, checks_step
from lem.app.sessions.here import Here
from lem.app.tasks import where
from lem.board.pages import kept
from lem.kernel.errors import Refusal
from lem.model.landing.world import Rules
from unit.landing.worlds import MOMENT, world
from unit.task.spaces import made, refusal, result, workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

TEAM = ".lem/settings.toml"
MAIN = '[branch]\nbase = "main"\n'
SLUG = "fix-the-login"
OTHER_OWNER = "GIT_TEST_ASSUME_DIFFERENT_OWNER"
REFETCH = "git fetch --refetch origin"
OWNERSHIP = "fatal: detected dubious ownership in repository"
# Each read git cannot answer (criterion 2, step 2): git's words the refusal's why carries, and
# the command its fix carries (step 3).
FAULTS = {
    "blob": ("bad file", REFETCH),
    "tree": ("Could not read", REFETCH),
    "owner": (OWNERSHIP, "git config --global --add safe.directory"),
}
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


def broken(checkout: Path, kind: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """The read of `main`'s team file that git cannot answer, by its `kind` (criterion 2,
    step 2): its blob or its tree gone, or the repository another owner's."""
    if kind == "owner":
        monkeypatch.setenv(OTHER_OWNER, "1")
    else:
        lost(checkout, kind)


@pytest.mark.parametrize("kind", FAULTS)
def test_a_landing_stops_on_the_same_fault_and_runs_no_command_of_the_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    mark = tmp_path / "ran"
    repo = ours(tmp_path, mark)
    space = workspace(repo.checkout, own_of(mark))
    made(space, SLUG)
    broken(repo.checkout, kind, monkeypatch)
    with pytest.raises(Refusal) as error:
        checks_step.run(repo.checkout, SLUG)
    words, repair = FAULTS[kind]
    assert error.value.code == "settings-base"
    assert words in error.value.why
    assert repair in error.value.fix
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
    assert "bad file" in error.value.why
    assert REFETCH in error.value.fix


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
    """A project as `git init` and a push make it, with no record of origin's default branch
    (the record of `RealRepo.init` deleted); its `main`
    holds the team's file, and the main checkout is on `fix/x`, whose own file names `named`
    as the base, committed and in the working tree (criterion 1, steps 1 and 2)."""
    repo = RealRepo.init(tmp_path / "repo", {TEAM: topics(TOPIC).encode()})
    run_git(repo.checkout, "remote", "set-head", "origin", "--delete")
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


def a_clone_of_the_branch_alone(tmp_path: Path) -> Path:
    """A clone of `fix/x` alone, a branch whose own file names itself as the base."""
    repo = RealRepo.init(tmp_path / "repo", {TEAM: topics(TOPIC).encode()})
    on_fix(repo, {TEAM: own_base("fix/x").encode()})
    run_git(repo.checkout, "push", "--quiet", "origin", "fix/x")
    clone = tmp_path / "clone"
    run_git(tmp_path, "clone", "--quiet", "-b", "fix/x", str(repo.origin), str(clone))
    return clone


def a_branch_that_deletes_the_file(tmp_path: Path) -> Path:
    """The main checkout on `fix/x`, a branch that deletes the team's file of `main`."""
    return deleted(tmp_path, topics(TOPIC)).checkout


@pytest.mark.parametrize(
    "checkout_of",
    [
        pytest.param(a_clone_of_the_branch_alone, id="a-clone-of-the-branch-alone"),
        pytest.param(
            a_branch_that_deletes_the_file,
            id="a-checked-out-branch-that-deletes-the-file",
        ),
    ],
)
def test_a_branch_that_names_itself_or_deletes_the_file_reads_the_file_of_main(
    tmp_path: Path, checkout_of: Callable[[Path], Path]
) -> None:
    assert topics_read(checkout_of(tmp_path)) == [TOPIC]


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


def board_of(repo: RealRepo, home: Path) -> Here:
    """The board server's workspace of `repo`'s main checkout, whose team's file is the one
    `main` holds: real git, and fakes of the ports the board's tick reads nothing from here."""
    space = workspace(repo.checkout, topics(TOPIC))
    ports = wiring.Ports(
        git=GitCli(environ=git_env()),
        forge=LocalForge(remote=repo),
        terminal=FakeTerminal(),
        harness=FakeHarness(),
        tracker=FakeTracker(),
        judge=FakeJudge(),
    )
    return Here(where=space, ports=ports, home=home)


def test_criterion_3_the_boards_next_kept_tick_reads_a_settings_commit_a_fetch_brought(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {TEAM: topics(TOPIC).encode()})
    run_git(repo.checkout, "remote", "set-head", "origin", "--auto")
    home = tmp_path / "home"
    here = board_of(repo, home)
    first = kept.Tick(
        before=None, here=here, home=home, environ=git_env(), now=0.0
    ).kept("")
    assert first.found.settings.flow.topics == (TOPIC,)
    local = run_git(repo.checkout, "rev-parse", "refs/heads/main")
    repo.outside_commit("main", {TEAM: topics(NEWER).encode()})
    run_git(repo.checkout, "fetch", "--quiet", "origin")
    assert run_git(repo.checkout, "rev-parse", "refs/heads/main") == local
    after = kept.Tick(
        before=first, here=here, home=home, environ=git_env(), now=1.0
    ).kept("")
    assert after.found.settings.flow.topics == (NEWER,)
