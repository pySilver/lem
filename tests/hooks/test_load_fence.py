"""The load fence of the `reach` hook, called in this process: a test run of a task's agent is held, with the line
that runs it through `lem fence -- `, on a machine that counts the places of its test runs; any
other call, and any call on a machine file that does not read or whose `load` or `slots` is of a
kind the app refuses, runs as it is: the reach hook prints `{}` for it. The line it offers puts `lem fence -- ` before each test run of the agent's line.
"""

import json
import os
import sys
from typing import TYPE_CHECKING

import pytest

from fakes.repo import run_git
from lem.hooks import load_fence, main, raw, test_runs
from lem.kernel import folders

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "fix-the-login"
TEST = "pytest -q"
OFFERED = f"`lem fence -- {TEST}`"
ENTRIES = (("pytest",), ("make", "test"))


class Exited(Exception):
    """`os._exit`, stood in: the code the entry exited with."""

    def __init__(self, code: int) -> None:
        super().__init__(code)
        self.code = code


def exited(code: int) -> None:
    """Stop the entry where `os._exit` would end its process."""
    raise Exited(code)


def checkout(folder: Path) -> Path:
    """A main checkout of this Lem, a repository with no commit, whose team's `[checks] tests`
    is `pytest`; the folder. The hook asks git for the base's committed file, and only a
    repository git can open answers "not there", so that the working file counts."""
    folder.mkdir(parents=True)
    run_git(folder, "init", "--quiet", "--initial-branch=main")
    (folder / ".lem" / "state").mkdir(parents=True)
    (folder / ".lem" / "settings.toml").write_text('[checks]\ntests = ["pytest"]\n')
    (folder / ".lem" / "state" / folders.MARKER).write_bytes(folders.FORM)
    return folder


def machine(folder: Path, text: str) -> dict[str, str]:
    """A home of this Lem whose `machine.toml` is `text`; the environment of a task's session."""
    home = folder / "lem"
    home.mkdir(parents=True)
    (home / folders.MARKER).write_bytes(folders.FORM)
    (home / "machine.toml").write_text(text)
    return {"XDG_CONFIG_HOME": str(folder), "LEM_TASK": SLUG}


def bash(cwd: Path, command: str = TEST) -> raw.Event:
    """The hook's event: Claude Code's `PreToolUse` of the Bash call `command` in `cwd`."""
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command},
        "cwd": str(cwd),
    }


def reason_of(said: str) -> str:
    """The reason of Claude Code's deny the hook printed."""
    decision = json.loads(said)["hookSpecificOutput"]
    assert decision["permissionDecision"] == "deny"
    return decision["permissionDecisionReason"]


def test_a_test_run_of_a_tasks_agent_is_held_on_a_machine_that_counts_its_places(
    tmp_path: Path,
) -> None:
    repo = checkout(tmp_path / "repo")
    environ = machine(tmp_path / "config", "[load]\nslots = 1\n")
    assert OFFERED in reason_of(load_fence.held(bash(repo), environ))
    task_less = {key: value for key, value in environ.items() if key != "LEM_TASK"}
    assert load_fence.held(bash(repo), task_less) == ""
    assert load_fence.held(bash(repo, "ls -la"), environ) == ""


@pytest.mark.parametrize(
    "text",
    [
        pytest.param('[load]\nslots = "two"\n', id="slots-a-text"),
        pytest.param('load = "two"\n', id="load-no-table"),
    ],
)
def test_a_machine_file_the_app_refuses_holds_no_call(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    text: str,
) -> None:
    repo = checkout(tmp_path / "repo")
    for name, value in machine(tmp_path / "config", text).items():
        monkeypatch.setenv(name, value)
    monkeypatch.delenv("CLAUDE_PLUGIN_ROOT", raising=False)
    received = json.dumps(bash(repo)).encode()
    monkeypatch.setattr(raw, "received", lambda: received)
    monkeypatch.setattr(sys, "argv", ["lem-hook", "reach"])
    monkeypatch.setattr(os, "_exit", exited)
    with pytest.raises(Exited) as stopped:
        main.main()
    assert stopped.value.code == 0
    assert json.loads(capsys.readouterr().out) == {}


@pytest.mark.parametrize(
    ("line", "offered"),
    [
        pytest.param("pytest -q", "lem fence -- pytest -q", id="plain"),
        pytest.param("A=1 pytest -q", "A=1 lem fence -- pytest -q", id="assignment"),
        pytest.param("env A=1 pytest", "lem fence -- env A=1 pytest", id="env"),
        pytest.param(
            "timeout 900 pytest", "lem fence -- timeout 900 pytest", id="timeout"
        ),
        pytest.param("time -p pytest", "lem fence -- time -p pytest", id="time"),
        pytest.param(
            "pytest a && pytest b",
            "lem fence -- pytest a && lem fence -- pytest b",
            id="two-runs",
        ),
        pytest.param(
            "echo ok && pytest -q", "echo ok && lem fence -- pytest -q", id="after-and"
        ),
        pytest.param(
            "cat ids | pytest -q", "cat ids | lem fence -- pytest -q", id="after-pipe"
        ),
        pytest.param("lem fence -- pytest", None, id="fenced-already"),
        pytest.param("echo pytest", None, id="no-run"),
        pytest.param(
            "bash -c 'pytest tests/unit -q'",
            "lem fence -- bash -c 'pytest tests/unit -q'",
            id="bash-c",
        ),
        pytest.param(
            "sh -c 'pytest -q' 2>&1",
            "lem fence -- sh -c 'pytest -q' 2>&1",
            id="sh-c",
        ),
        pytest.param(
            "zsh -lc 'cd web && pytest'",
            "lem fence -- zsh -lc 'cd web && pytest'",
            id="zsh-lc",
        ),
        pytest.param(
            "bash -c 'pytest'>run.log",
            "lem fence -- bash -c 'pytest'>run.log",
            id="glued-redirection",
        ),
        pytest.param("make test", "lem fence -- make test", id="make-test"),
        pytest.param(
            "bash -c 'make test'", "lem fence -- bash -c 'make test'", id="bash-c-make"
        ),
        pytest.param('bash -c "$TESTS"', None, id="opaque-text"),
        pytest.param("./run-tests.sh", None, id="script"),
        pytest.param("bash -c 'pytest'2>&1", None, id="glued-word"),
    ],
)
def test_the_fence_offers_the_line_with_its_prefix_before_each_test_run(
    line: str, offered: str | None
) -> None:
    assert test_runs.offered(line, ENTRIES) == offered
