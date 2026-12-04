"""The async Stop hook at the manifest line and against the sessions agterm stand-in: while the
program of a page of `lem ask page` runs over the session, it marks the session `blocked` again,
and not after the page ended (criterion 12 of
`docs/plans/2026-12-04-questions-on-plannotator.md`)."""

import os
import subprocess
import tempfile
from typing import TYPE_CHECKING

import pytest

from contract.agterm_standin import install
from hooks.claude_code import LINES, claude_environ, hooked
from lem.hooks import page_mark, raw, stop, stop_agterm

if TYPE_CHECKING:
    from pathlib import Path

    from contract.agterm_standin import Standin

# How long the stop hook may take with its input never closed, in seconds: under `raw.WAIT`,
# the most a hook that reads its event waits for it, so a stop hook that read it would fail here.
ENDS_WITHIN = raw.WAIT * 0.75
SESSION = "S-1"
MARK = ["session", "status", "blocked", "--auto-reset", "--target", SESSION]


def test_the_hook_is_silent_outside_agterm() -> None:
    ran = hooked(
        "stop",
        b"{}",
        AGTERM_SESSION_ID="",
        AGTERM_SOCKET="",
        AGT_SESSION_ID="",
        AGT_SOCKET="",
    )
    assert (ran.returncode, ran.stdout, ran.stderr) == (0, b"", b"")


def test_a_stdin_that_stays_open_does_not_keep_the_stop_hook_alive() -> None:
    child = subprocess.Popen(
        ["/bin/sh", "-c", LINES["stop"]],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=claude_environ({}),
        cwd=tempfile.gettempdir(),
    )
    try:
        assert child.wait(timeout=ENDS_WITHIN) == 0
        assert child.stdout is not None
        assert child.stdout.read() == b""
    finally:
        assert child.stdin is not None
        child.stdin.close()
        if child.poll() is None:
            child.kill()
            child.wait()


def ended_pid() -> int:
    """The id of a process that ended."""
    done = subprocess.Popen(["/usr/bin/true"])
    done.wait()
    return done.pid


def setup(tmp_path: Path, pid: int | None = None) -> tuple[Standin, dict[str, str]]:
    """agterm with the session marked `active` again, and the file of a page of `lem ask page`
    over it whose program is the process `pid` (this one by default, which runs)."""
    marker = page_mark.path(str(tmp_path), SESSION)
    assert marker is not None
    page_mark.write(
        marker, os.getpid() if pid is None else pid, "q1-20260101T090000Z/1"
    )
    node = {"id": SESSION, "workspace": "W-1", "status": "active"}
    agterm = install(tmp_path / "agterm", [node])
    return agterm, agterm.environ(
        AGTERM_ENABLED="1",
        AGTERM_SESSION_ID=SESSION,
        AGTERM_SOCKET=str(tmp_path / "agterm.sock"),
        AGTERM_WINDOW_ID="W-1",
        CLAUDE_CODE_SESSION_ATTENDED="1",
        TMPDIR=str(tmp_path),
    )


def test_stop_restores_the_mark_while_the_page_runs_and_stops_after_it_ends(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    agterm, env = setup(tmp_path)
    marker = page_mark.path(str(tmp_path), SESSION)
    assert marker is not None
    steps = iter(("first", "active", "ended"))

    def in_parallel(_delay: float) -> None:
        step = next(steps)
        (node,) = agterm.sessions()
        if step == "active":
            node["status"] = "active"
            agterm.change(sessions=[node])
        if step == "ended":
            page_mark.remove(marker)

    # The recheck's own sleep only: `subprocess` waits for each agtermctl call through
    # `time.sleep`, and a busy machine would spend a step of the recheck there.
    monkeypatch.setattr(stop_agterm, "sleep", in_parallel)
    monkeypatch.setattr(stop_agterm, "gettempdir", lambda: str(tmp_path))
    assert stop.answer(env, None) == ""
    assert agterm.calls() == [["tree", "--json"], MARK, ["tree", "--json"], MARK]
    assert agterm.raw()[0][-4:] == [
        "--socket",
        env["AGTERM_SOCKET"],
        "--window",
        env["AGTERM_WINDOW_ID"],
    ]


def test_a_session_still_marked_blocked_takes_no_second_mark(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    agterm, env = setup(tmp_path)
    (node,) = agterm.sessions()
    node["status"] = "blocked"
    agterm.change(sessions=[node])
    monkeypatch.setattr(stop_agterm, "sleep", lambda _delay: None)
    monkeypatch.setattr(stop_agterm, "gettempdir", lambda: str(tmp_path))
    assert stop.answer(env, None) == ""
    assert agterm.calls() == [["tree", "--json"]] * len(stop_agterm.RECHECKS)


def test_a_page_whose_program_ended_marks_nothing_and_calls_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    agterm, env = setup(tmp_path, ended_pid())
    monkeypatch.setattr(stop_agterm, "sleep", lambda _delay: None)
    monkeypatch.setattr(stop_agterm, "gettempdir", lambda: str(tmp_path))
    assert stop.answer(env, None) == ""
    assert agterm.calls() == []


def test_a_session_with_no_page_calls_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    agterm, env = setup(tmp_path)
    other = page_mark.path(str(tmp_path), "S-2")
    assert other is not None
    page_mark.write(other, os.getpid(), "q1-20260101T090000Z/1")
    mine = page_mark.path(str(tmp_path), SESSION)
    assert mine is not None
    page_mark.remove(mine)
    monkeypatch.setattr(stop_agterm, "sleep", lambda _delay: None)
    monkeypatch.setattr(stop_agterm, "gettempdir", lambda: str(tmp_path))
    assert stop.answer(env, None) == ""
    assert agterm.calls() == []


def test_stop_is_silent_when_the_socket_does_not_answer(tmp_path: Path) -> None:
    agterm, env = setup(tmp_path)
    agterm.change(fail="tree")
    ran = hooked("stop", b"", **env)
    assert (ran.returncode, ran.stdout, ran.stderr) == (0, b"", b"")
    assert agterm.calls() == [["tree", "--json"]]


def test_stop_is_silent_when_the_status_call_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    agterm, env = setup(tmp_path)
    agterm.change(fail="session")
    monkeypatch.setattr(stop_agterm, "sleep", lambda _delay: None)
    monkeypatch.setattr(stop_agterm, "gettempdir", lambda: str(tmp_path))
    assert stop.answer(env, None) == ""
    assert capsys.readouterr() == ("", "")
    assert agterm.calls() == [["tree", "--json"], MARK]


def test_a_stalled_agterm_command_cannot_hold_the_hook(tmp_path: Path) -> None:
    agterm, env = setup(tmp_path)
    agterm.change(stall="tree")
    ran = subprocess.run(
        ["/bin/sh", "-c", LINES["stop"]],
        capture_output=True,
        env=claude_environ(env),
        input=b"",
        timeout=5,
        check=False,
    )
    assert (ran.returncode, ran.stdout, ran.stderr) == (0, b"", b"")
    pid = int((agterm.folder / "stalled.pid").read_text())
    with pytest.raises(ProcessLookupError):
        os.kill(pid, 0)
