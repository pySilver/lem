"""The scan as a scheduled job and as a command of any folder: its job's session closes with `lem
session close-job` from a folder in no repository, `lem uninstall` names its cronn job, and its
verbs put no repository on the machine's list (the plan of 2026-12-08, task 2, question 13)."""

import os
from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.terminal import FakeTerminal
from lem.app.sessions import agents, closing_job
from lem.board import workspaces
from lem.cli.uninstall.cronn import runs_lem
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.ports.terminal import Pane
from unit.task.spaces import refusal, workspace

if TYPE_CHECKING:
    from pathlib import Path


def never(_every: float) -> None:
    """A pause the case never reaches."""
    raise AssertionError("the job's session was not selected")


def test_a_scans_job_closes_from_a_folder_in_no_repository() -> None:
    terminal = FakeTerminal(caller="S-SCAN")
    terminal.panes["S-SCAN"] = Pane(id="S-SCAN", name="scan")
    terminal.grounds["S-SCAN"] = ("/usr/local/bin/claude", "/lem scan")
    got = closing_job.close_job_anywhere(terminal, None, 0.0, never)
    assert (got.closed, got.job) == (True, "/lem scan")
    assert terminal.closed == ["S-SCAN"]


def test_a_session_the_owner_started_stays_open_in_any_folder() -> None:
    terminal = FakeTerminal(caller="S-HIS")
    terminal.panes["S-HIS"] = Pane(id="S-HIS", name="main")
    terminal.grounds["S-HIS"] = ("/usr/local/bin/claude",)
    with pytest.raises(Refusal) as his:
        closing_job.close_job_anywhere(terminal, None, 0.0, never)
    assert his.value.code == "not-a-job"
    assert "/lem scan" in his.value.why
    assert terminal.closed == []


def test_close_job_outside_a_repository_reads_only_the_terminal(tmp_path: Path) -> None:
    ran = lem("session", "close-job", cwd=tmp_path)
    assert refusal(ran)["code"] == "no-session"


def test_a_scans_line_is_a_jobs_line() -> None:
    assert agents.job_line(("claude", "/lem scan")) == "/lem scan"


def test_uninstall_names_a_cronn_job_that_sends_the_scan() -> None:
    assert runs_lem("JOB_PROMPT='/lem scan' /cronn/jobs/agent-session-job.sh")


def test_the_scans_verbs_put_no_repository_on_the_machines_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A home of Lem for this case alone: the run's home is shared by the cases of one worker,
    # and another case puts its own checkout on the machine's list there.
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    checkout = tmp_path / "shop"
    workspace(checkout)
    ran = lem("scan", "begin", cwd=checkout)
    assert refusal(ran)["code"] == "no-session"
    assert workspaces.listed(paths.home(os.environ)) == ()
