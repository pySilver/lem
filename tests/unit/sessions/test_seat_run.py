"""One child seat, its task brief, its native reply and its restricted tools."""

import tomllib
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.repo import RealRepo, run_git
from lem.adapters import seat_command, seat_process, seat_profile, seat_reply
from lem.cli.seat import run as seat_cli
from lem.hooks import corrections
from lem.kernel.errors import Refusal
from lem.ports.harness import Seat

if TYPE_CHECKING:
    from pathlib import Path

THREAD = "054deba1-34dd-48d3-961f-be9d5a74a49c"
CODEX = Seat(agent="codex", model="chosen-model", effort="high")
REACH = seat_profile.Reach(
    worktree="/repo/.lem/worktrees/one",
    git_dir="/repo/.git/worktrees/one",
    common="/repo/.git",
    ref="refs/heads/feat/one",
    task="/repo/.lem/state/tasks/one",
)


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


def test_a_codex_builder_writes_its_reach_and_keeps_the_rules_and_reviewers_only_read() -> (
    None
):
    """Criterion 5: the builder's profile writes the worktree, its git folders and the task's
    folder, and the developer's rules stay on, so that the `lem` rule runs its `lem` outside."""
    builder = seat_command.codex(CODEX, seat_command.Access(reach=REACH), ())
    granted = builder[builder.index('default_permissions="lem_worker"') + 2]
    table = tomllib.loads(f"t = {granted.partition('=')[2]}")["t"]
    assert {path for path, mode in table.items() if mode == "write"} == {
        ":tmpdir",
        REACH.worktree,
        REACH.git_dir,
        REACH.task,
        "/repo/.git/objects",
        "/repo/.git/refs/heads/feat/one",
        "/repo/.git/refs/heads/feat/one.lock",
        "/repo/.git/logs/refs/heads/feat/one",
        "/repo/.git/packed-refs",
        "/repo/.git/packed-refs.lock",
    }
    assert table[":root"] == "read"
    assert "--ignore-rules" not in builder
    assert "--sandbox" not in builder
    reader = seat_command.codex(CODEX, seat_command.Access(), ())
    assert reader[reader.index("--sandbox") + 1] == "read-only"
    assert "--ignore-rules" in reader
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
    """Criterion 4.2: no `--safe-mode`, which turns off CLAUDE.md, skills, plugins and hooks, no
    `--restricted`, which ignores the user's, the project's and the local settings, where the
    developer's plugins and hooks are on, and no `--tools`, whose list of built-in tools leaves out
    the `Skill` tool that loads a skill (review 1, must-fix 7). Each flag is one that `claude
    --help` of Claude Code 2.1.346 lists (read 2026-12-12)."""
    seat = Seat(agent="claude", model="opus", effort="high")
    builder = seat_command.claude(seat, seat_command.Access(reach=REACH))
    assert builder == [
        "claude",
        "--print",
        "--output-format",
        "json",
        "--strict-mcp-config",
        "--permission-prompts",
        "none",
        "--permission-mode",
        "acceptEdits",
        "--settings",
        seat_command.CLAUDE_SANDBOX,
        "--add-dir",
        REACH.task,
        "--model",
        "opus",
        "--effort",
        "high",
        "--no-session-persistence",
    ]
    reader = seat_command.claude(seat, seat_command.Access())
    assert "--safe-mode" not in reader


def test_a_claude_merger_has_a_shell_in_a_sandbox_that_writes_nothing(
    tmp_path: Path,
) -> None:
    """A merge agent that `lem seat run SLUG merger` starts runs `lem version`, `git diff` and
    `lem decisions list` (`merge_brief.FOLLOW`, `prompts/merge.md`), so it gets the shell, held
    by Claude Code's sandbox from writing its working directory, and no edit tool (review 1,
    must-fix 8).

    Criterion 3 of `docs/plans/2026-12-12-codex-seats-must-fix-left-open.md`: Claude Code's
    sandbox writes the shared git folder of a linked worktree (`seat_command.claude_reach`), so
    the merger's sandbox also denies the worktree's own git folder and the common git folder,
    where `git branch -f fix/report-dates HEAD~1` would move the task's branch; a Codex merger
    keeps Codex's read-only sandbox."""
    repo = RealRepo.init(tmp_path.resolve() / "repo", {"report.py": b"dates\n"})
    tree = tmp_path.resolve() / "tree"
    run_git(repo.checkout, "worktree", "add", "-b", "fix/report-dates", str(tree))
    call = seat_cli.Call(slug="one", role="merger", brief="brief.md")
    access = seat_cli.access_of(call, tree, tmp_path / "task")
    merger = seat_command.claude(Seat(agent="claude"), access)
    assert merger[merger.index("--tools") + 1] == "Read,Glob,Grep,Bash"
    assert "--restricted" in merger
    sandbox = msgspec.json.decode(merger[merger.index("--settings") + 1])["sandbox"]
    assert sandbox["enabled"] is True
    assert sandbox["autoAllowBashIfSandboxed"] is True
    assert sandbox["allowUnsandboxedCommands"] is False
    denied = set(sandbox["filesystem"]["denyWrite"])
    assert denied >= {
        str(tree),
        str(repo.checkout / ".git" / "worktrees" / "tree"),
        str(repo.checkout / ".git"),
    }, denied
    assert "excludedCommands" not in sandbox
    codex_merger = seat_command.codex(CODEX, access, ())
    assert codex_merger[codex_merger.index("--sandbox") + 1] == "read-only"
    assert "--ignore-rules" in codex_merger


def test_a_seats_refusal_keeps_the_agents_own_error_words() -> None:
    """Task 3 of `docs/plans/2026-12-12-codex-seats-must-fix-left-open.md`: `lem seat failed`
    reads a usage limit from the agent's own words, so the refusal of a turn that did not
    succeed keeps them: Claude Code's result text, and the message of Codex's failed turn."""
    limit = "You've hit your session limit · resets 3pm (Europe/Warsaw)"
    claude = msgspec.json.encode(
        {
            "type": "result",
            "subtype": "success",
            "is_error": True,
            "session_id": THREAD,
            "result": limit,
        }
    )
    with pytest.raises(Refusal) as refused:
        seat_reply.claude(claude)
    assert refused.value.code == "seat-run"
    assert limit in refused.value.why, refused.value.why
    words = "You've hit your usage limit. Try again at 3:05 PM."
    codex = stream(
        {"type": "thread.started", "thread_id": THREAD},
        {"type": "turn.started"},
        {"type": "turn.failed", "error": {"message": words}},
    )
    with pytest.raises(Refusal) as failed:
        seat_reply.codex(codex)
    assert failed.value.code == "seat-run"
    assert words in failed.value.why, failed.value.why


def test_a_claude_workers_brief_is_never_taken_for_the_owners_words(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The child runs Lem's correction hook, which reads its prompt as a turn; the brief opens
    with the builder's rules, which that hook alone would send as typed words."""
    brief = "---\nname: lem-builder\n---\nBuild the task."
    assert corrections.typed(brief)
    sent: list[str] = []

    def called(
        words: list[str], cwd: Path, environ: dict[str, str], prompt: str
    ) -> bytes:
        sent.append(prompt)
        return msgspec.json.encode(
            {
                "type": "result",
                "subtype": "success",
                "is_error": False,
                "session_id": THREAD,
                "result": "built",
            }
        )

    monkeypatch.setattr(seat_process, "call", called)
    seat = Seat(agent="claude", model="opus", effort="high")
    reply = seat_process.run(
        seat, tmp_path, brief, access=seat_command.Access(reach=REACH)
    )
    assert reply.text == "built"
    assert brief in sent[0]
    assert not corrections.typed(sent[0])
