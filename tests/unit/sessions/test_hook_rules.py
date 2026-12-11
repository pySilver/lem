"""The rules of the plugin's hooks, called as functions: the main checkout from a task's worktree,
the task's name, the framed line the store reads, the other `lem`, the correction gate, the
server's start, and the task's state after a compaction."""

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
    precompact,
    serve,
    session,
    transcript,
    versions,
    where,
)
from lem.hooks import fence as hook_fence
from lem.kernel import fence, folders, paths
from lem.records import sessions as records
from lem.records.corrections import Correction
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


def test_a_relative_gitdir_is_read_from_its_files_folder(tmp_path: Path) -> None:
    main = tmp_path / "repo"
    (main / ".git" / "worktrees" / "t").mkdir(parents=True)
    (main / ".git" / "worktrees" / "t" / "commondir").write_text("../..\n")
    tree = tmp_path / "t"
    tree.mkdir()
    (tree / ".git").write_text("gitdir: ../repo/.git/worktrees/t\n")
    assert where.checkout_of(str(tree)) == str(main.resolve())


@pytest.mark.parametrize(
    ("named", "slug"),
    [
        ("gift-note", "gift-note"),
        (" gift-note2 \n", "gift-note2"),
        ("", None),
        ("Gift-Note", None),
        ("gift_note", None),
        ("-gift", None),
        ("gift--note", None),
        ("../x", None),
    ],
)
def test_the_task_is_lem_task_when_it_is_a_tasks_name(
    named: str, slug: str | None
) -> None:
    assert where.slug_of({"LEM_TASK": named}) == slug


def test_the_framed_line_is_one_the_store_reads(tmp_path: Path) -> None:
    found: dict[str, object] = {
        "session_id": "c1",
        "transcript_path": "/t/c1.jsonl",
        "source": "fork",
    }
    frame = session.framed(found, "/s/tasks/gift-note", {"AGTERM_SESSION_ID": "S-1"})
    assert frame is not None
    assert frame.startswith(b"\n")
    assert frame.endswith(b"\n")
    state = tmp_path / "state"
    task = state / "tasks" / "gift-note"
    task.mkdir(parents=True)
    (state / folders.MARKER).write_bytes(folders.FORM)
    (task / sessions.SESSIONS).write_bytes(b'{"v": 1, "cut off' + frame)
    read = sessions.read(task)
    assert [(line.source, line.claude, line.pane) for line in read] == [
        ("fork", "c1", "S-1")
    ]
    assert session.VERSION == records.VERSION
    broken: tuple[dict[str, object], ...] = (
        {**found, "source": "later"},
        {**found, "session_id": ""},
        {},
    )
    for event in broken:
        assert session.framed(event, "/s/tasks/gift-note", {}) is None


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


def test_the_hooks_root_is_the_apps_root() -> None:
    assert versions.app_root() == str(paths.root())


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


def test_the_queue_is_in_the_state_of_a_repository_of_lem_of_this_form(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    state = repo / ".lem" / "state"
    (repo / ".git").mkdir(parents=True)
    event: dict[str, object] = {"cwd": str(repo)}
    assert corrections.queue_of(event, {}) is None
    (repo / ".lem").mkdir()
    (repo / ".lem" / "settings.toml").write_text("")
    # an absent state folder is made and marked
    assert corrections.queue_of(event, {}) == str(state.resolve())
    assert (state / folders.MARKER).read_bytes() == folders.FORM
    (state / folders.MARKER).unlink()
    (state / "events.jsonl").write_text("")
    assert corrections.queue_of(event, {}) is None
    assert not (state / folders.MARKER).exists()
    assert corrections.queue_of({}, {"CLAUDE_PROJECT_DIR": str(repo)}) is None


def test_a_state_folder_with_only_its_ignore_file_is_marked(tmp_path: Path) -> None:
    state = tmp_path / "state"
    state.mkdir()
    (state / ".gitignore").write_text("*\n")
    assert marker.ours(str(state), marker.STATE_EMPTY) is True
    assert (state / folders.MARKER).read_bytes() == folders.FORM
    assert marker.ours(str(state), marker.STATE_EMPTY) is True
    home = tmp_path / "home"
    home.mkdir()
    (home / ".gitignore").write_text("*\n")
    assert marker.ours(str(home), frozenset()) is False
    assert (marker.FORM, where.MARKER) == (folders.FORM, folders.MARKER)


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


def test_the_agents_last_text_is_read_across_a_line_separator(tmp_path: Path) -> None:
    newest = "Pushed.\u2028Next: the review."
    lines = (
        {
            "type": "assistant",
            "message": {"content": [{"type": "text", "text": "Old."}]},
        },
        {
            "type": "assistant",
            "message": {"content": [{"type": "text", "text": newest}]},
        },
        {"type": "assistant", "message": {"content": "no blocks"}},
        {"type": "user", "message": {"content": [{"type": "text", "text": "mine"}]}},
        [1],
    )
    talk = tmp_path / "talk.jsonl"
    talk.write_text("".join(f"{json.dumps(line)}\n" for line in lines) + "{cut off")
    assert transcript.last_text(str(talk)) == newest
    assert transcript.last_text(str(tmp_path / "none.jsonl")) == ""


def test_a_correction_has_the_keys_msgspec_writes_for_its_struct() -> None:
    body = handoff.correction("c1", "/repo", "fix the login", "/none.jsonl")
    decoded = msgspec.json.decode(body, type=Correction)
    assert decoded.previous == handoff.NO_PREVIOUS
    # beside the correction's keys, the transcript (and the prompt's id when the event gives
    # one), which the queue never holds and the worker reads to tell who typed the message
    written = json.loads(body)
    assert written.pop("transcript") == "/none.jsonl"
    assert "prompt_id" not in written
    assert json.loads(msgspec.json.encode(decoded)) == written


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


def test_the_state_after_a_compaction_reads_past_a_record_it_does_not_know(
    tmp_path: Path,
) -> None:
    assert precompact.newest_state(str(tmp_path)) == "the task's record does not read"
    (tmp_path / "task.json").write_text(json.dumps([1]))
    assert precompact.newest_state(str(tmp_path)) == "the task's record holds no task"
    record = {
        "task": {"status": "landing", "hold": {"kind": "blocked", "why": "red"}},
        "journal": [{"kind": "state", "line": 3}, "x"],
    }
    (tmp_path / "task.json").write_text(json.dumps(record))
    assert precompact.newest_state(str(tmp_path)) == (
        "status: landing; hold: blocked; newest state line: none written yet"
    )


def test_a_hard_link_of_the_apps_command_is_the_app(tmp_path: Path) -> None:
    own = lem_file(tmp_path / "app")
    (tmp_path / "hard").mkdir()
    (tmp_path / "hard" / "lem").hardlink_to(own)
    assert other.same(str(tmp_path / "hard" / "lem"), own)
    assert other.other_lem(searched(f"{tmp_path / 'hard'}"), own) is None
    assert other.same(own, str(tmp_path / "gone")) is False


def test_a_homebrew_keg_is_named_by_the_folder_homebrew_links_it_into(
    tmp_path: Path,
) -> None:
    keg = tmp_path / "brew" / "Cellar" / "lem" / "1.0.0" / "libexec" / "bin"
    own = lem_file(keg)
    old = lem_file(tmp_path / "old")
    brew = tmp_path / "brew" / "bin"
    unlinked = other.other_lem(searched(f"{tmp_path / 'old'}:/usr/bin"), own)
    assert unlinked == (
        f"lem: {old} comes first on PATH, and it is not Lem's command {own}; the owner runs "
        f"`brew link lem` and puts {brew} before {tmp_path / 'old'} in his PATH"
    )
    brew.mkdir()
    (brew / "lem").symlink_to("../Cellar/lem/1.0.0/libexec/bin/lem")
    linked = other.other_lem(searched(f"{tmp_path / 'old'}:/usr/bin"), own)
    assert linked == (
        f"lem: {old} comes first on PATH, and it is not Lem's command {own}; the owner puts "
        f"{brew} before {tmp_path / 'old'} in his PATH"
    )
    assert str(keg) not in (linked or "").rpartition("owner")[2]


def test_a_tool_of_uv_is_named_by_the_folder_uv_links_it_into(tmp_path: Path) -> None:
    own = lem_file(tmp_path / "uv" / "tools" / "lem" / "bin")
    old = lem_file(tmp_path / "old")
    links = tmp_path / "home" / ".local" / "bin"
    links.mkdir(parents=True)
    (links / "lem").symlink_to(own)
    environ = {"PATH": str(tmp_path / "old"), "HOME": str(tmp_path / "home")}
    assert other.other_lem(environ, own) == (
        f"lem: {old} comes first on PATH, and it is not Lem's command {own}; the owner puts "
        f"{links} before {tmp_path / 'old'} in his PATH"
    )
    environ["XDG_BIN_HOME"] = str(tmp_path / "elsewhere")
    assert other.other_lem(environ, own) == (
        f"lem: {old} comes first on PATH, and it is not Lem's command {own}; the owner puts "
        f"{tmp_path / 'uv' / 'tools' / 'lem' / 'bin'} before {tmp_path / 'old'} in his PATH"
    )
