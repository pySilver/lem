"""One child seat, its task brief, its native reply and its restricted tools."""

from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.adapters import seat_command, seat_process, seat_reply
from lem.cli.seat import run as seat_cli
from lem.kernel.errors import Refusal
from lem.ports.harness import Seat

if TYPE_CHECKING:
    from pathlib import Path

THREAD = "054deba1-34dd-48d3-961f-be9d5a74a49c"
CODEX = Seat(agent="codex", model="chosen-model", effort="high")


def stream(*events: dict[str, object]) -> bytes:
    return b"\n".join(map(msgspec.json.encode, events))


def native(thread: str = THREAD) -> bytes:
    return stream(
        {"type": "thread.started", "thread_id": thread},
        {"type": "item.completed", "item": {"type": "command_execution"}},
        {"type": "item.completed", "item": {"type": "agent_message", "text": "answer"}},
        {"type": "turn.completed"},
    )


def test_review_and_resume_have_the_same_tools_and_take_only_the_final_message(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: list[list[str]] = []

    def called(
        words: list[str], cwd: Path, environ: dict[str, str], prompt: str
    ) -> bytes:
        assert cwd == tmp_path
        assert "CODEX_THREAD_ID" not in environ
        assert words[: len(seat_command.codex_cli())] == seat_command.codex_cli()
        if "mcp" in words:
            return b'[{"name":"inbox","enabled":true}]'
        assert prompt == "read the brief"
        seen.append(words)
        return native()

    monkeypatch.setenv("CODEX_THREAD_ID", "lead")
    monkeypatch.setattr(seat_process, "call", called)
    for access in (seat_command.Access(keep=True), seat_command.Access(resume=THREAD)):
        reply = seat_process.run(CODEX, tmp_path, "read the brief", access=access)
        assert reply == seat_reply.Reply(text="answer", session_id=THREAD)
    for command in seen:
        assert command[command.index("--sandbox") + 1] == "read-only"
        assert command[command.index("--model") + 1] == CODEX.model
        assert "mcp_servers.inbox.enabled=false" in command
        assert command[-1] == "-"
    assert seen[-1][-3:] == ["resume", THREAD, "-"]


def test_a_replacement_thread_cannot_answer_for_the_pair(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(seat_process, "servers", lambda *_: ())
    monkeypatch.setattr(seat_process, "call", lambda *_: native())
    with pytest.raises(Refusal, match="another conversation"):
        seat_process.run(
            CODEX,
            tmp_path,
            "read",
            access=seat_command.Access(resume=str(THREAD).replace("1", "2")),
        )


@pytest.mark.parametrize("event", ["turn.failed", "turn.started"])
def test_a_partial_answer_cannot_complete_a_turn(event: str) -> None:
    partial = native().rsplit(b"\n", 1)[0] + b"\n" + stream({"type": event})
    with pytest.raises(Refusal):
        seat_reply.codex(partial)


def test_builder_gets_a_worktree_and_reviewers_only_read() -> None:
    builder = seat_command.codex(CODEX, seat_command.Access(write=True), ())
    assert builder[builder.index("--sandbox") + 1] == "workspace-write"
    reviewer = seat_command.claude(Seat(agent="claude"), seat_command.Access())
    assert reviewer[reviewer.index("--tools") + 1] == "Read,Glob,Grep"
    assert "--strict-mcp-config" in reviewer


def test_a_brief_symlink_cannot_send_another_tasks_words(tmp_path: Path) -> None:
    task = tmp_path / "task"
    task.mkdir()
    other = tmp_path / "other"
    other.write_text("outside")
    linked = task / "brief"
    linked.symlink_to(other)
    call = seat_cli.Call(slug="task", role="reviewer", brief=str(linked))
    with pytest.raises(Refusal, match="outside the task"):
        seat_cli.prompt_of(call, task, task / "tree")


def test_a_claude_builder_keeps_the_owners_rules_and_each_flag_is_claudes() -> None:
    """No `--safe-mode`: it turns off CLAUDE.md, skills, plugins and hooks. Each flag is one
    that `claude --help` of Claude Code 2.1.341 lists (read 2026-12-10)."""
    seat = Seat(agent="claude", model="opus", effort="high")
    builder = seat_command.claude(seat, seat_command.Access(write=True))
    assert builder == [
        "claude",
        "--print",
        "--output-format",
        "json",
        "--restricted",
        "--strict-mcp-config",
        "--permission-prompts",
        "none",
        "--tools",
        "Read,Glob,Grep,Edit,Write,Bash",
        "--permission-mode",
        "acceptEdits",
        "--settings",
        seat_command.CLAUDE_SANDBOX,
        "--model",
        "opus",
        "--effort",
        "high",
        "--no-session-persistence",
    ]
    reader = seat_command.claude(seat, seat_command.Access())
    assert "--safe-mode" not in reader
