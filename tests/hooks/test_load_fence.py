"""The load fence as Claude Code runs it: the manifest's line through `hooks/run`, with a Bash
event of a task's agent, in a real repository: a test run goes through `lem fence` at any load
on a machine that counts its places, and only at a high load on one that does not. The app is
this checkout's hook with the machine's load average set by the case, since no case can set the
real one."""

import json
import sys
from typing import TYPE_CHECKING

from fakes.repo import RealRepo, run_git
from hooks.claude_code import hooked
from lem.kernel import folders

if TYPE_CHECKING:
    from pathlib import Path

TEST = ".venv/bin/python -I -B tests"
RUN = f"{TEST} --level unit tests/unit/landing/test_checks.py"
LISTED = f'[branch]\nbase = "main"\n\n[checks]\ntests = ["{TEST}"]\n'
UNLISTED = '[branch]\nbase = "main"\n'
TEAM = ".lem/settings.toml"


def loaded(folder: Path, load: float) -> Path:
    """A `lem-hook` in `folder` that runs this checkout's hooks on a machine whose load
    average of the last minute is `load`."""
    folder.mkdir(parents=True, exist_ok=True)
    hook = folder / "lem-hook"
    code = (
        f"import os; os.getloadavg = lambda: ({load}, 0.0, 0.0); "
        "from lem.hooks import main; main.main()"
    )
    hook.write_text(f"#!/bin/sh\nexec '{sys.executable}' -I -B -c '{code}' \"$@\"\n")
    hook.chmod(0o755)
    return hook


def repository(folder: Path, settings: str) -> RealRepo:
    """A repository that uses this Lem, with the team's file `settings` on `main`."""
    repo = RealRepo.init(folder, {TEAM: settings.encode()})
    (repo.checkout / ".lem" / "state").mkdir(parents=True)
    (repo.checkout / ".lem" / "state" / folders.MARKER).write_bytes(folders.FORM)
    return repo


def worktree(repo: RealRepo, settings: str) -> Path:
    """A task's worktree whose branch commits the team's file `settings`."""
    tree = repo.checkout / ".lem" / "worktrees" / "export-notes"
    run_git(
        repo.checkout,
        "worktree",
        "add",
        "--quiet",
        "-b",
        "feat/export-notes",
        str(tree),
    )
    (tree / TEAM).write_text(settings)
    run_git(tree, "commit", "--quiet", "--all", "--message", "drop the test list")
    return tree


def bash(folder: Path, command: str) -> bytes:
    """A PreToolUse event of a Bash call in `folder`."""
    event = {
        "session_id": "c0ffee",
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command, "description": "run the tests"},
        "cwd": str(folder),
        "agent_id": "a1",
        "agent_type": "lem:lem-builder",
    }
    return json.dumps(event).encode()


def fenced(
    tmp_path: Path, folder: Path, command: str, load: float, **environ: str
) -> bytes:
    """What the hook prints for `command` in `folder` at the load `load`, from a session of
    the task `fix-the-login`."""
    ran = hooked(
        "load-fence",
        bash(folder, command),
        LEM_HOOK_BIN=str(loaded(tmp_path / "bin", load)),
        XDG_CONFIG_HOME=str(tmp_path / "config"),
        **environ,
    )
    assert (ran.returncode, ran.stderr) == (0, b"")
    return ran.stdout


def reason(said: bytes) -> str:
    """The reason of a deny the hook printed."""
    decision = json.loads(said)["hookSpecificOutput"]
    assert decision["hookEventName"] == "PreToolUse"
    assert decision["permissionDecision"] == "deny"
    return decision["permissionDecisionReason"]


def test_a_branch_that_drops_the_list_still_has_its_test_runs_fenced(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", LISTED)
    tree = worktree(repo, UNLISTED)
    said = reason(fenced(tmp_path, tree, RUN, 3.0))
    assert said.startswith("Lem counts the test runs of this machine (2 at one time)")
    assert f"`lem fence -- {RUN}`" in said
    assert fenced(tmp_path, tree, "git status", 3.0) == b""


def test_a_main_checkout_on_another_branch_reads_the_list_of_the_base(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", LISTED)
    run_git(repo.checkout, "checkout", "--quiet", "-b", "try-out")
    (repo.checkout / TEAM).write_text(UNLISTED)
    said = reason(fenced(tmp_path, repo.checkout, f"cd /w && {RUN}", 118.0))
    assert f"`cd /w && lem fence -- {RUN}`" in said


def test_the_base_the_defaults_file_names_gives_the_list_on_another_branch(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", "[branch]\nbase = 'release'\n")
    remotes = repo.checkout / ".git" / "refs" / "remotes" / "origin"
    remotes.mkdir(parents=True, exist_ok=True)
    (remotes / "HEAD").write_text("ref: refs/remotes/origin/main\n")
    run_git(repo.checkout, "checkout", "--quiet", "-B", "release", "main")
    (repo.checkout / TEAM).write_text(LISTED.replace('"main"', '"release"'))
    run_git(repo.checkout, "commit", "--quiet", "--all", "--message", "the list")
    run_git(repo.checkout, "checkout", "--quiet", "-B", "topic", "main")
    (repo.checkout / TEAM).write_text(UNLISTED)
    said = reason(fenced(tmp_path, repo.checkout, RUN, 118.0))
    assert f"`lem fence -- {RUN}`" in said


def test_a_wrapped_test_run_is_denied_at_a_low_load_and_a_serial_one_is_not(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", LISTED)
    typed = f"timeout 900 {RUN}"
    said = reason(fenced(tmp_path, repo.checkout, typed, 0.4))
    assert f"run `lem fence -- {typed}`." in said
    serial = f"timeout 900 lem serial -- {RUN}"
    assert fenced(tmp_path, repo.checkout, serial, 0.4) == b""


def machine(tmp_path: Path, body: str) -> None:
    """The machine's settings `body` in the home of the cases."""
    home = tmp_path / "config" / "lem"
    home.mkdir(parents=True, exist_ok=True)
    (home / folders.MARKER).write_bytes(folders.FORM)
    (home / "machine.toml").write_text(body)


def test_with_no_count_below_the_number_or_with_a_start_of_0_a_test_run_starts_as_typed(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", LISTED)
    machine(tmp_path, "[load]\nslots = 0\n")
    assert fenced(tmp_path, repo.checkout, RUN, 12.0) == b""
    assert fenced(tmp_path, repo.checkout, RUN, 39.9) == b""
    assert reason(fenced(tmp_path, repo.checkout, RUN, 40.0)).startswith(
        "The load is 40, at 40"
    )
    machine(tmp_path, "[load]\nstart = 0\nslots = 0\n")
    assert fenced(tmp_path, repo.checkout, RUN, 118.0) == b""


def test_a_session_that_is_no_tasks_starts_no_app_and_runs_its_test(
    tmp_path: Path,
) -> None:
    repo = repository(tmp_path / "repo", LISTED)
    assert fenced(tmp_path, repo.checkout, RUN, 118.0, LEM_TASK="") == b""
    mark = tmp_path / "started"
    app = tmp_path / "stand-in" / "lem-hook"
    app.parent.mkdir()
    app.write_text(f"#!/bin/sh\ntouch '{mark}'\n")
    app.chmod(0o755)
    event = bash(repo.checkout, RUN)
    ran = hooked("load-fence", event, LEM_HOOK_BIN=str(app), LEM_TASK="")
    assert (ran.returncode, ran.stdout, ran.stderr, mark.exists()) == (
        0,
        b"",
        b"",
        False,
    )
    hooked("load-fence", event, LEM_HOOK_BIN=str(app))
    assert mark.exists()
