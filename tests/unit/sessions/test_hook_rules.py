"""The rules of the plugin's hooks, called as functions: the main checkout from a task's worktree,
the other `lem`, the correction gate, and the server's start."""

import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from fakes.trips import tripped
from lem.hooks import (
    claims,
    corrections,
    handoff,
    marker,
    other,
    raw,
    serve,
    session,
    where,
)
from lem.hooks import fence as hook_fence
from lem.kernel import fence, folders
from lem.store import sessions
from unit.sessions.tag_reads import read_by_tag, tag_src

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.fixture
def outside() -> Iterator[Path]:
    """A folder outside the test's own root, removed after the case."""
    folder = Path(tempfile.mkdtemp(prefix="lem-outside-", dir="/tmp"))
    yield folder
    shutil.rmtree(folder)


def test_a_worktree_reaches_the_state_of_its_main_checkout(tmp_path: Path) -> None:
    main = tmp_path / "repo"
    (main / ".git" / "worktrees" / "gift-note").mkdir(parents=True)
    (main / ".git" / "worktrees" / "gift-note" / "commondir").write_text("../..\n")
    tree = main / ".lem" / "worktrees" / "gift-note"
    (tree / "src").mkdir(parents=True)
    (tree / ".git").write_text(f"gitdir: {main}/.git/worktrees/gift-note\n")
    assert where.checkout_of(str(tree / "src")) == str(main.resolve())
    assert where.checkout_of(str(main)) == str(main.resolve())
    assert where.checkout_of("/") is None


def lem_file(folder: Path) -> str:
    """A command `lem` in `folder`."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "lem"
    path.write_text("#!/bin/sh\n")
    path.chmod(0o755)
    return str(path)


def searched(path: str) -> dict[str, str]:
    """An environment whose search path is `path`, with a home of no links."""
    return {"PATH": path, "HOME": "/nowhere"}


def test_another_lem_first_is_named_by_its_real_path(tmp_path: Path) -> None:
    own = lem_file(tmp_path / "app" / "bin")
    old = lem_file(tmp_path / "old")
    linked = tmp_path / "links"
    linked.mkdir()
    (linked / "lem").symlink_to(own)
    app = str(tmp_path / "app" / "bin")
    assert other.other_lem(searched(f"{tmp_path / 'none'}:{app}"), own) is None
    assert other.other_lem(searched(f"{linked}:{old}"), own) is None
    said = other.other_lem(searched(f"{tmp_path / 'old'}:{linked}"), own)
    assert said == (
        f"lem: {old} comes first on PATH, and it is not Lem's command {own}; the owner "
        f"puts {linked} before {tmp_path / 'old'} in his PATH"
    )
    assert (
        other.other_lem(searched(f"{tmp_path / 'old'}"), str(tmp_path / "gone" / "lem"))
        is None
    )


@pytest.mark.parametrize(
    ("prompt", "typed"),
    [
        ("fix the login", True),
        ("  ", False),
        ("/lem status", False),
        ("<command-name>/cost</command-name>", False),
        ("[peer chat] hello", False),
        ("This session is being continued from a previous one", False),
    ],
)
def test_a_correction_is_words_the_owner_typed(*, prompt: str, typed: bool) -> None:
    assert corrections.typed(prompt) is typed


def test_corrections_need_the_machines_yes_in_a_home_of_this_lem(
    tmp_path: Path,
) -> None:
    home = tmp_path / "config"
    environ = {"XDG_CONFIG_HOME": str(home)}
    assert corrections.machine_says_yes(environ) is False
    (home / "lem").mkdir(parents=True)
    (home / "lem" / "machine.toml").write_text("[corrections]\ncollect = true\n")
    # a home of Lem 0.3: its yes was the Lem before's
    assert corrections.machine_says_yes(environ) is False
    (home / "lem" / folders.MARKER).write_bytes(folders.FORM)
    assert corrections.machine_says_yes(environ) is True
    (home / "lem" / "machine.toml").write_text("[corrections\n")
    assert corrections.machine_says_yes(environ) is False
    (home / "lem" / "machine.toml").write_text("[corrections]\ncollect = 1\n")
    assert corrections.machine_says_yes(environ) is False
    # the word yes is a text, not the boolean: only `collect = true` is his yes
    (home / "lem" / "machine.toml").write_text('[corrections]\ncollect = "yes"\n')
    assert corrections.machine_says_yes(environ) is False
    assert corrections.machine_says_yes({"XDG_CONFIG_HOME": "relative"}) is False


def test_a_folder_outside_the_tests_root_is_never_marked_and_keeps_the_trip(
    outside: Path,
) -> None:
    absent = outside / "state"
    assert marker.ours(str(absent), marker.STATE_EMPTY) is False
    tripped(absent)
    assert list(outside.iterdir()) == []
    names = (hook_fence.TEST_ROOT, hook_fence.REACHED, hook_fence.CASE)
    assert names == (fence.TEST_ROOT, fence.REACHED, fence.CASE)


def test_one_message_is_claimed_once_and_a_stale_claim_gives_way(
    tmp_path: Path,
) -> None:
    state = str(tmp_path)
    first = claims.claim(state, "c1", "fix the login")
    assert first is not None
    assert claims.claim(state, "c1", "fix the login") is None
    assert claims.claim(state, "c2", "fix the login") is not None
    assert claims.claim(state, "c1", "fix the logout") is not None
    then = time.time() - claims.CLAIM_SECONDS
    os.utime(first, (then, then))
    assert claims.claim(state, "c1", "fix the login") == first
    assert all("fix" not in path.name for path in (tmp_path / claims.CLAIMS).iterdir())


def test_the_hand_off_file_is_a_new_file_and_never_written_through_a_link(
    tmp_path: Path,
) -> None:
    there = tmp_path / "1-1.json"
    there.write_bytes(b"there before")
    with pytest.raises(FileExistsError):
        handoff.written(str(there), b"never push without asking")
    notes = tmp_path / "notes.txt"
    notes.write_bytes(b"the owner's own notes")
    link = tmp_path / "2-1.json"
    link.symlink_to(notes)
    with pytest.raises(FileExistsError):
        handoff.written(str(link), b"never push without asking")
    assert there.read_bytes() == b"there before"
    assert notes.read_bytes() == b"the owner's own notes"
    assert link.is_symlink()


def test_the_hook_starts_its_worker_detached_and_waits_for_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    popen = Mock()
    waits = {name: Mock() for name in ("run", "call", "check_call")}
    monkeypatch.setattr(subprocess, "Popen", popen)
    for name, waited in waits.items():
        monkeypatch.setattr(subprocess, name, waited)
    assert handoff.handed(str(tmp_path), b"{}", "/app/bin/lem") is True
    (path,) = (tmp_path / handoff.WAITING).iterdir()
    (started,) = popen.call_args_list
    assert started.args == (["/app/bin/lem", "corrections", "worker", str(path)],)
    streams = {started.kwargs[name] for name in ("stdin", "stdout", "stderr")}
    assert streams == {subprocess.DEVNULL}
    assert started.kwargs["start_new_session"] is True
    # no `wait`, `communicate` or other call on the child: the hook returns at once
    assert popen.return_value.mock_calls == []
    assert [name for name, waited in waits.items() if waited.called] == []


def test_the_server_starts_for_the_main_checkout_of_a_repository_of_lem_unless_it_is_off(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    event: dict[str, object] = {"cwd": str(repo)}
    assert serve.wanted(event, {}) is None
    (repo / ".lem").mkdir()
    (repo / ".lem" / "settings.toml").write_text("")
    main = str(repo.resolve())
    # a fresh clone: the settings git tracks, and no state folder yet
    assert serve.wanted(event, {}) == main
    (repo / ".lem" / "state").mkdir()
    (repo / ".lem" / "state" / ".gitignore").write_text("*\n")
    assert serve.wanted(event, {}) == main
    (repo / ".lem" / "state" / "events.jsonl").write_text("")
    assert serve.wanted(event, {}) is None
    (repo / ".lem" / "state" / folders.MARKER).write_bytes(folders.FORM)
    assert serve.wanted(event, {}) == main
    assert serve.wanted(event, {"LEM_SERVE": "off"}) is None
    assert serve.wanted({}, {"CLAUDE_PROJECT_DIR": str(repo)}) == main
    worktree = repo / ".lem" / "worktrees" / "fix-the-login"
    (repo / ".git" / "worktrees" / "fix-the-login").mkdir(parents=True)
    (repo / ".git" / "worktrees" / "fix-the-login" / "commondir").write_text("../..\n")
    worktree.mkdir(parents=True)
    gitdir = repo / ".git" / "worktrees" / "fix-the-login"
    (worktree / ".git").write_text(f"gitdir: {gitdir}\n")
    assert serve.wanted({"cwd": str(worktree)}, {}) == main


def test_a_codex_session_judges_the_path_of_the_agents_shell_not_the_hooks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A Codex hook runs with the `codex` process's PATH, and the agent's shell gets the one
    Codex's `shell_environment_policy` gives: the line names the first `lem` of the agent's
    PATH, and there is none where the hook cannot know that PATH."""
    own = lem_file(tmp_path / "app")
    old = lem_file(tmp_path / "old")
    monkeypatch.setattr(other, "own_command", lambda: own)
    monkeypatch.chdir(tmp_path)
    codex = tmp_path / "codex"
    codex.mkdir()

    def started(hooks: str, agents: str, policy: str = "") -> str:
        # `-c`, not a login shell, so that no startup file of the machine changes the PATH
        (codex / "config.toml").write_text(
            "allow_login_shell = false\n[shell_environment_policy]\n"
            f"set = {{ PATH = {json.dumps(agents)} }}\n{policy}"
        )
        environ = {
            "LEM_AGENT": "codex",
            "PATH": hooks,
            "HOME": str(tmp_path),
            "CODEX_HOME": str(codex),
        }
        return session.answer(environ, None)

    old_first = f"{tmp_path / 'old'}:{tmp_path / 'app'}:/usr/bin:/bin"
    own_first = f"{tmp_path / 'app'}:{tmp_path / 'old'}:/usr/bin:/bin"
    assert started(old_first, own_first) == ""
    assert old in json.loads(started(own_first, old_first))["systemMessage"]
    assert started(old_first, own_first, 'exclude = ["SOME_NAME"]\n') == ""


TASK = "gift-note"
SOL = "codex/gpt-6.2-sol:high"
# The keys of a session line that the release before reads, and the line `export LEM_LAUNCH=''`
# that the hook of a marked start puts in `CLAUDE_ENV_FILE`, so that its commands see no mark.
OLD_KEYS = {
    "v",
    "at",
    "source",
    "claude",
    "transcript",
    "pane",
    "task",
    "agent",
    "child",
}
HIDE = "export LEM_LAUNCH=''"


@pytest.fixture(scope="module")
def tag(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The `src` of the tag of Lem 0.4.37, extracted once for the module."""
    return tag_src(tmp_path_factory.mktemp("tag"))


def warning_of(said: str) -> str | None:
    """The `systemMessage` of what the hook printed, None when it printed none."""
    try:
        shown = json.loads(said)
    except json.JSONDecodeError:
        return None
    return shown.get("systemMessage") if isinstance(shown, dict) else None


@pytest.mark.parametrize(
    ("marks", "launch", "warned"),
    [
        pytest.param(
            {"LEM_LAUNCH": "1", "CLAUDE_ENV_FILE": "env"},
            True,
            False,
            id="a-claude-code-launch-with-the-mark",
        ),
        pytest.param(
            {"LEM_LAUNCH": "", "CLAUDE_ENV_FILE": "env"},
            False,
            False,
            id="a-claude-code-probe-under-the-hidden-mark",
        ),
        pytest.param(
            {"CLAUDE_ENV_FILE": "env"},
            False,
            False,
            id="a-claude-code-start-with-no-mark",
        ),
        pytest.param(
            {"LEM_LAUNCH": "1", "CLAUDE_ENV_FILE": "gone/env"},
            False,
            True,
            id="a-claude-code-launch-whose-hide-fails",
        ),
        pytest.param(
            {"LEM_AGENT": "codex", "LEM_SEAT": SOL, "LEM_LAUNCH": "1"},
            True,
            False,
            id="a-codex-lead-with-the-mark-and-its-seat",
        ),
        pytest.param(
            {"LEM_AGENT": "codex", "LEM_LAUNCH": ""},
            False,
            False,
            id="a-codex-helper-under-the-launch-lines-policy",
        ),
    ],
)
def test_a_session_line_says_whether_its_start_saw_the_mark_and_the_release_before_reads_it(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    tag: Path,
    marks: dict[str, str],
    *,
    launch: bool,
    warned: bool,
) -> None:
    """The `session-start` hook writes `launch` true only for a start that saw `LEM_LAUNCH=1` and,
    on Claude Code, hid it from its commands in `CLAUDE_ENV_FILE`; a hide that fails writes false
    and warns the owner. The line keeps each key of the release before, a Codex lead's seat, and
    Lem 0.4.37's reader reads it; this release reads a line of no `agent` as Claude Code's."""
    checkout = tmp_path / "repo"
    (checkout / ".git").mkdir(parents=True)
    folder = checkout / ".lem" / "state" / "tasks" / TASK
    folder.mkdir(parents=True)
    (checkout / ".lem" / "settings.toml").write_text("")
    (checkout / ".lem" / "state" / folders.MARKER).write_bytes(folders.FORM)
    event = {
        "session_id": "thread",
        "transcript_path": "/t",
        "source": "startup",
        "cwd": str(checkout),
        "hook_event_name": "SessionStart",
    }
    monkeypatch.setattr(raw, "event", lambda: event)
    # the `lem` first on this machine's PATH is no part of the case
    monkeypatch.setattr(session, "another_lem", lambda _environ: None)
    monkeypatch.chdir(tmp_path)
    environ = {
        "LEM_TASK": TASK,
        "AGTERM_SESSION_ID": "pane-1",
        "PATH": "/usr/bin:/bin",
        "HOME": str(tmp_path),
        "XDG_CONFIG_HOME": str(tmp_path / "config"),
        **marks,
    }
    if "CLAUDE_ENV_FILE" in marks:
        environ["CLAUDE_ENV_FILE"] = str(tmp_path / marks["CLAUDE_ENV_FILE"])
    said = session.answer(environ, None)
    (raw_line,) = filter(None, (folder / "sessions.jsonl").read_text().splitlines())
    wire = json.loads(raw_line)
    seat = marks.get("LEM_SEAT")
    assert (wire.get("launch"), warning_of(said) is not None) == (launch, warned), said
    if launch and "CLAUDE_ENV_FILE" in marks:
        hidden = Path(environ["CLAUDE_ENV_FILE"]).read_text().splitlines()
        assert HIDE in hidden
    assert (wire["v"], wire.get("seat"), "seat" in wire) == (1, seat, seat is not None)
    assert OLD_KEYS | ({"seat"} if seat else set()) <= set(wire)
    agent = marks.get("LEM_AGENT", "claude")
    (line,) = sessions.read(folder)
    assert (line.agent, line.session_id, line.pane, line.seat) == (
        agent,
        "thread",
        "pane-1",
        seat,
    )
    (old,) = read_by_tag(tag, folder)["lines"]
    assert (old["agent"], old["claude"], old["pane"], old["seat"], old["task"]) == (
        agent,
        "thread",
        "pane-1",
        seat,
        TASK,
    )
    keyless = {key: value for key, value in wire.items() if key != "agent"}
    before = sessions.decoded(json.dumps(keyless).encode())
    assert before is not None
    assert (before.agent, before.session_id) == ("claude", "thread")
