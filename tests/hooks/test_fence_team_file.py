"""The load fence reads the team's file by the rules of `lem settings show`, and fails open
(`docs/plans/2026-12-11-team-settings-read-from-the-base-or-refused.md`, task 3; criterion 3).

The hook runs as Claude Code runs it, the manifest's line through `hooks/run`, with a Bash event
of a task's agent, on a machine that counts its test runs (`[load] slots = 1`), in a real
repository whose main checkout is on `fix/x`, a branch whose own file lists `ls` as a test run.
Where Lem refuses the read (no default of origin while `main` holds the file, or a blob of
`main`'s file that git cannot read), the hook holds nothing: `ls -la` runs at once. Where the
read is sound, the list of the newer copy of `main` holds a test run with its `lem fence -- `
line; where the main checkout is on `main` and the developer deleted its file and did not commit
the deletion, Lem is not set up there, and the hook holds nothing either.

With no default of origin and the main checkout on `main`, the hook reads `main`'s own tips as
the app does: a lost blob of `main`'s file holds no call, and the app refuses the same
repository; `main`'s own file that reads holds a test run, and another branch at `main`'s
commit that holds the file holds none.

On a machine that counts no places (`slots = 0`), the hook holds no call at any load, also where
its `machine.toml` still names a `[load] start` below that load
(`docs/plans/2026-12-12-fewer-test-runs-at-once.md`, criterion 5).
"""

import json
import sys
from typing import TYPE_CHECKING

import pytest

from fakes.repo import RealRepo, git_env, run_git, write
from hooks.claude_code import hooked
from lem.adapters.git_cli import GitCli
from lem.kernel import folders
from lem.kernel.errors import Refusal
from lem.settings.base import team_text

if TYPE_CHECKING:
    from pathlib import Path

TEAM = ".lem/settings.toml"
TEST = ".venv/bin/python -I -B tests"
RUN = f"{TEST} --level unit"
MAIN = '[branch]\nbase = "main"\n'
LISTED = f'{MAIN}\n[checks]\ntests = ["{TEST}"]\n'
# The file of `fix/x`: itself as the base, no topic, and `ls` as a test run.
OWN = '[branch]\nbase = "fix/x"\n\n[flow]\ntopics = []\n\n[checks]\ntests = ["ls"]\n'
LISTING = "ls -la"


def loaded(folder: Path, load: float = 0.4) -> Path:
    """A `lem-hook` in `folder` that runs this checkout's hooks on a machine whose load average
    of the last minute is `load`, low unless a case names one: the fence holds a call for the
    count of its places alone."""
    folder.mkdir(parents=True, exist_ok=True)
    hook = folder / "lem-hook"
    code = (
        f"import os; os.getloadavg = lambda: ({load}, 0.0, 0.0); "
        "from lem.hooks import main; main.main()"
    )
    hook.write_text(f"#!/bin/sh\nexec '{sys.executable}' -I -B -c '{code}' \"$@\"\n")
    hook.chmod(0o755)
    return hook


def repository(folder: Path, team: str) -> RealRepo:
    """A repository that uses this Lem, with the team's file `team` on `main`, pushed; origin
    names no default branch, as after `git init`, `git remote add origin` and a push."""
    repo = RealRepo.init(folder, {TEAM: team.encode()})
    run_git(repo.checkout, "remote", "set-head", "origin", "--delete")
    (repo.checkout / ".lem" / "state").mkdir(parents=True)
    (repo.checkout / ".lem" / "state" / folders.MARKER).write_bytes(folders.FORM)
    return repo


def on_fix(repo: RealRepo, team: str) -> None:
    """The main checkout on a new branch `fix/x` whose team's file is `team`, committed and in
    the working tree."""
    run_git(repo.checkout, "checkout", "--quiet", "-b", "fix/x")
    write(repo.checkout, {TEAM: team.encode()})
    run_git(repo.checkout, "commit", "--quiet", "--all", "--message", "fix: x")


def bash(folder: Path, command: str) -> bytes:
    """A PreToolUse event of a Bash call in `folder`."""
    event = {
        "session_id": "c0ffee",
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command, "description": "run it"},
        "cwd": str(folder),
        "agent_id": "a1",
        "agent_type": "lem:lem-builder",
    }
    return json.dumps(event).encode()


def fenced(
    tmp_path: Path,
    folder: Path,
    command: str,
    machine: str = "[load]\nslots = 1\n",
    load: float = 0.4,
) -> bytes:
    """What the hook prints for `command` in `folder`, from a session of the task
    `fix-the-login`, on a machine of one place for its test runs unless a case names its
    `machine.toml` and its load."""
    home = tmp_path / "config" / "lem"
    home.mkdir(parents=True, exist_ok=True)
    (home / folders.MARKER).write_bytes(folders.FORM)
    (home / "machine.toml").write_text(machine)
    ran = hooked(
        "reach",
        bash(folder, command),
        LEM_HOOK_BIN=str(loaded(tmp_path / "bin", load)),
        XDG_CONFIG_HOME=str(tmp_path / "config"),
    )
    assert (ran.returncode, ran.stderr) == (0, b"")
    return ran.stdout


def test_with_no_default_of_origin_the_branchs_own_list_holds_no_call(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", LISTED)
    on_fix(repo, OWN)
    assert json.loads(fenced(tmp_path, repo.checkout, LISTING)) == {}


def test_a_blob_of_mains_file_that_git_cannot_read_holds_no_call(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", LISTED)
    run_git(repo.checkout, "remote", "set-head", "origin", "--auto")
    blob = run_git(repo.checkout, "rev-parse", f"main:{TEAM}")
    on_fix(repo, OWN)
    (repo.checkout / ".git" / "objects" / blob[:2] / blob[2:]).unlink()
    assert json.loads(fenced(tmp_path, repo.checkout, LISTING)) == {}


def test_the_list_of_the_newer_copy_of_main_holds_a_test_run(tmp_path: Path) -> None:
    repo = repository(tmp_path / "repo", MAIN)
    run_git(repo.checkout, "remote", "set-head", "origin", "--auto")
    repo.outside_commit("main", {TEAM: LISTED.encode()})
    run_git(repo.checkout, "fetch", "--quiet", "origin")
    on_fix(repo, OWN)
    said = fenced(tmp_path, repo.checkout, RUN)
    assert said, "the hook let the test run start"
    decision = json.loads(said)["hookSpecificOutput"]
    assert decision["permissionDecision"] == "deny"
    assert f"`lem fence -- {RUN}`" in decision["permissionDecisionReason"]


def test_a_deletion_of_the_file_on_main_not_committed_holds_no_call(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", LISTED)
    run_git(repo.checkout, "remote", "set-head", "origin", "--auto")
    (repo.checkout / TEAM).unlink()
    assert json.loads(fenced(tmp_path, repo.checkout, RUN)) == {}


def test_a_lost_blob_of_the_checked_out_branchs_file_holds_no_call(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", LISTED)
    assert (repo.checkout / TEAM).read_text() == LISTED
    blob = run_git(repo.checkout, "rev-parse", f"main:{TEAM}")
    (repo.checkout / ".git" / "objects" / blob[:2] / blob[2:]).unlink()
    assert json.loads(fenced(tmp_path, repo.checkout, RUN)) == {}
    with pytest.raises(Refusal) as refused:
        team_text(repo.checkout, GitCli(environ=git_env()))
    assert refused.value.code == "settings-base"
    assert "git fetch --refetch origin" in refused.value.fix


def test_the_checked_out_branchs_own_file_holds_a_test_run_with_no_default(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", LISTED)
    said = fenced(tmp_path, repo.checkout, RUN)
    assert said, "the hook let the test run start"
    decision = json.loads(said)["hookSpecificOutput"]
    assert decision["permissionDecision"] == "deny"
    assert f"`lem fence -- {RUN}`" in decision["permissionDecisionReason"]


def test_a_branch_at_the_checked_out_commit_that_holds_the_file_holds_no_call(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", LISTED)
    run_git(repo.checkout, "branch", "scratch", "main")
    assert json.loads(fenced(tmp_path, repo.checkout, RUN)) == {}


def test_a_machine_that_counts_no_places_holds_no_call_at_a_load_above_its_old_start(
    tmp_path: Path,
) -> None:
    # Criterion 5 of docs/plans/2026-12-12-fewer-test-runs-at-once.md: a `machine.toml` that
    # still says `[load] start = 40` changes no start, and with `slots = 0` the hook holds no
    # test run at a load of 55.
    repo = repository(tmp_path / "repo", LISTED)
    machine = "[load]\nstart = 40\nslots = 0\n"
    assert json.loads(fenced(tmp_path, repo.checkout, RUN, machine, 55.0)) == {}
