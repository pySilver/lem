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

import msgspec
import pytest

from fakes.trips import tripped
from lem.hooks import (
    claims,
    corrections,
    handoff,
    marker,
    other,
    serve,
    session,
    where,
)
from lem.hooks import fence as hook_fence
from lem.kernel import fence, folders
from lem.store import sessions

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


def test_a_codex_session_line_names_its_agent_and_an_older_release_reads_it() -> None:
    found: dict[str, object] = {
        "session_id": "thread",
        "transcript_path": "/t",
        "source": "startup",
    }
    environ = {"LEM_AGENT": "codex", "AGTERM_SESSION_ID": "pane-1"}
    encoded = session.framed(found, "/s/tasks/gift-note", environ)
    assert encoded is not None
    wire = json.loads(encoded)
    assert (wire["claude"], wire["pane"]) == ("thread", "pane-1")
    old_keys = {"v", "at", "source", "claude", "transcript", "pane", "task"}
    assert old_keys <= set(wire)
    line = sessions.decoded(json.dumps(wire).encode())
    assert line is not None
    assert (line.agent, line.session_id) == ("codex", "thread")
    assert wire.pop("agent") == "codex"
    old = sessions.decoded(json.dumps(wire).encode())
    assert old is not None
    assert (old.agent, old.session_id) == ("claude", "thread")
    claude = session.framed(found, "/s/tasks/gift-note", {"AGTERM_SESSION_ID": "p"})
    assert claude is not None
    assert json.loads(claude)["agent"] == "claude"


class OldSessionLine(msgspec.Struct, frozen=True, kw_only=True):
    """A session line as Lem 0.4.27 reads it: no `agent` and no `seat`, and every other key
    of a line read past."""

    version: int = msgspec.field(name="v")
    at: str
    source: str
    claude: str
    transcript: str
    pane: str | None = None
    task: str


def test_a_codex_leads_line_keeps_its_seat_and_a_claude_line_names_none() -> None:
    """The criteria read runs on the session's own family with the model of its line's seat;
    the release before reads the line past the new key, and Claude Code's line is as before."""
    found: dict[str, object] = {
        "session_id": "thread",
        "transcript_path": "/t",
        "source": "startup",
    }
    environ = {"LEM_AGENT": "codex", "LEM_SEAT": "codex/gpt-6.2-sol:high"}
    encoded = session.framed(found, "/s/tasks/gift-note", environ)
    assert encoded is not None
    line = sessions.decoded(encoded.strip())
    assert line is not None
    assert (line.agent, line.seat) == ("codex", "codex/gpt-6.2-sol:high")
    old = msgspec.json.decode(encoded.strip(), type=OldSessionLine)
    assert (old.claude, old.task) == ("thread", "gift-note")
    claude = session.framed(found, "/s/tasks/gift-note", {})
    assert claude is not None
    assert "seat" not in json.loads(claude)
    read = sessions.decoded(claude.strip())
    assert read is not None
    assert read.seat is None
