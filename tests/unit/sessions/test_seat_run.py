"""One child seat, its task brief, its native reply and its restricted tools."""

import os
import tomllib
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.repo import local_checkout, run_git
from lem.adapters import seat_command, seat_process, seat_profile, seat_reply
from lem.app.criteria import grill_brief
from lem.app.landing import merge_brief
from lem.cli.seat import run as seat_cli
from lem.hooks import corrections
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.ports.harness import Seat

if TYPE_CHECKING:
    from pathlib import Path

# The Homebrew links that `paths.lasting` reads, as this machine has them: a brief's first line
# is written with these, before a case puts a link of its own in their place.
OPT = paths.OPT
THREAD = "054deba1-34dd-48d3-961f-be9d5a74a49c"
CODEX = Seat(agent="codex", model="chosen-model", effort="high")
REACH = seat_profile.Reach(
    worktree="/repo/.lem/worktrees/one",
    git_dir="/repo/.git/worktrees/one",
    common="/repo/.git",
    ref="refs/heads/feat/one",
    task="/repo/.lem/state/tasks/one",
)


@pytest.fixture
def lem_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """Lem's root by the name of an `opt` link that holds it, as `paths.lasting` gives it: the
    name that an upgrade, which removes the keg, leaves on the new release's folder."""
    root = paths.root().resolve()
    link = tmp_path / "opt" / "lem"
    link.parent.mkdir()
    link.symlink_to(root.parent)
    monkeypatch.setattr(paths, "OPT", (link,))
    return str(link / root.name)


def laid_out(tmp_path: Path) -> tuple[Path, Path, Path]:
    """A main checkout, the task's worktree and the task's folder, where Lem puts them."""
    checkout = local_checkout(tmp_path.resolve() / "repo", {"report.py": b"dates\n"})
    tree = checkout / ".lem" / "worktrees" / "one"
    run_git(checkout, "worktree", "add", "-b", "fix/report-dates", str(tree))
    task = checkout / ".lem" / "state" / "tasks" / "one"
    task.mkdir(parents=True)
    return checkout, tree, task


def added(words: list[str]) -> set[str]:
    """The folders that the `--add-dir` words of a seat's line give it."""
    return {words[at + 1] for at, word in enumerate(words) if word == "--add-dir"}


def standing(name: str) -> str:
    """A standing text of Lem by its absolute path, through the links this machine has."""
    return str(paths.lasting(paths.root(), OPT) / "skills" / "lem" / "prompts" / name)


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


def test_a_claude_builder_keeps_the_owners_rules_and_each_flag_is_claudes(
    lem_root: str,
) -> None:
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
        "auto",
        "--settings",
        seat_command.CLAUDE_SANDBOX,
        "--add-dir",
        REACH.task,
        "--allowedTools",
        f"Read(/{lem_root}/skills/**)",
        f"Read(/{lem_root}/agents/**)",
        f"Read(/{paths.root().resolve()}/skills/**)",
        f"Read(/{paths.root().resolve()}/agents/**)",
        "Read(//repo/.lem/lessons.md)",
        "--model",
        "opus",
        "--effort",
        "high",
        "--no-session-persistence",
    ]
    sandbox = msgspec.json.decode(seat_command.CLAUDE_SANDBOX)["sandbox"]
    assert sandbox["failIfUnavailable"] and sandbox["enabled"]
    assert not sandbox["allowUnsandboxedCommands"]
    assert not sandbox["autoAllowBashIfSandboxed"]
    assert sandbox["excludedCommands"] == []
    reader = seat_command.claude(seat, seat_command.Access())
    assert "--safe-mode" not in reader


def test_a_claude_merger_reads_the_task_folder_and_its_standing_text(
    tmp_path: Path, lem_root: str
) -> None:
    """Criterion 1 of `docs/plans/2026-12-14-merge-agent-reads-the-task-folder.md`: a merge agent
    opens `reviews/review-2.md` of the task folder, under `.lem/state/tasks/` of the main
    checkout, and `skills/lem/prompts/merge.md` under Lem's root with its Read tool, whose reach
    is its working directory and each folder that `--add-dir` adds. Lem's root is named through
    the `opt` link, so that a brief kept for a repeated start outlives an upgrade; and the first
    line of its brief names its standing text by that path, since `lem version` does not reach
    Lem's home from the merge agent's sandbox."""
    checkout, tree, task = laid_out(tmp_path)
    call = seat_cli.Call(slug="one", role="merger", brief="brief.md")
    merger = seat_command.claude(
        Seat(agent="claude"), seat_cli.access_of(call, tree, task)
    )
    assert added(merger) >= {str(checkout), lem_root}
    assert standing("merge.md") in merge_brief.FOLLOW
    assert "lem version" not in merge_brief.FOLLOW


def test_a_claude_merger_has_a_shell_in_a_sandbox_that_writes_nothing(
    tmp_path: Path, lem_root: str
) -> None:
    """A merge agent that `lem seat run SLUG merger` starts runs read-only commands such as `git
    diff` (`prompts/merge.md`), so it gets the shell, held by Claude Code's sandbox from writing
    its working directory, and no edit tool (review 1, must-fix 8).

    Criterion 3 of `docs/plans/2026-12-12-codex-seats-must-fix-left-open.md`: Claude Code's
    sandbox writes the shared git folder of a linked worktree (`seat_command.claude_reach`), so
    the merger's sandbox also denies the worktree's own git folder and the common git folder,
    where `git branch -f fix/report-dates HEAD~1` would move the task's branch; a Codex merger
    keeps Codex's read-only sandbox.

    Criterion 3 of `docs/plans/2026-12-14-merge-agent-reads-the-task-folder.md`: that sandbox
    also writes each folder that `--add-dir` adds, so it denies the main checkout, which holds
    the task folder and its `task.json`, and Lem's root, where a `touch` would otherwise go
    through."""
    checkout, tree, task = laid_out(tmp_path)
    call = seat_cli.Call(slug="one", role="merger", brief="brief.md")
    access = seat_cli.access_of(call, tree, task)
    merger = seat_command.claude(Seat(agent="claude"), access)
    assert merger[merger.index("--tools") + 1] == "Read,Glob,Grep,Bash"
    assert "--restricted" in merger
    sandbox = msgspec.json.decode(merger[merger.index("--settings") + 1])["sandbox"]
    assert sandbox["enabled"] is True
    assert sandbox["autoAllowBashIfSandboxed"] is False
    assert sandbox["allowUnsandboxedCommands"] is False
    assert sandbox["filesystem"]["denyWrite"] == [
        str(tree),
        str(checkout / ".git" / "worktrees" / "one"),
        str(checkout / ".git"),
        str(checkout),
        lem_root,
    ]
    assert "excludedCommands" not in sandbox
    codex_merger = seat_command.codex(CODEX, access, ())
    assert codex_merger[codex_merger.index("--sandbox") + 1] == "read-only"
    assert "--ignore-rules" in codex_merger


@pytest.mark.parametrize("role", ["planner", "reviewer", "scout"])
def test_each_other_claude_reader_reads_the_main_checkout_and_lems_root(
    tmp_path: Path, lem_root: str, role: seat_cli.Role
) -> None:
    """Criterion 4 of `docs/plans/2026-12-14-merge-agent-reads-the-task-folder.md`: the planner
    and the reviewer read the plan and the talk's turns in the task folder, and the scout and
    each of them its standing text under Lem's root, with the file tools alone, which write
    nothing. The grilling agent's brief names its standing text by its absolute path, since a
    grilling agent with no shell cannot run `lem version`."""
    checkout, tree, task = laid_out(tmp_path)
    where = checkout if role == "scout" else tree
    call = seat_cli.Call(slug="one", role=role, brief="brief.md")
    reader = seat_command.claude(
        Seat(agent="claude"), seat_cli.access_of(call, where, task)
    )
    assert added(reader) >= {str(checkout), lem_root}
    assert reader[reader.index("--tools") + 1] == "Read,Glob,Grep"
    assert "--restricted" in reader
    assert standing("grilling.md") in grill_brief.FOLLOW
    assert "lem version" not in grill_brief.FOLLOW


def test_a_claude_worker_gets_its_own_scratch_and_a_brief_the_hook_skips(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The child needs a short folder of its own for Bash. Its correction hook must also
    skip the brief, which opens with the builder's rules and looks like typed words."""
    brief = "---\nname: lem-builder\n---\nBuild the task."
    assert corrections.typed(brief)
    sent: list[str] = []

    def called(
        words: list[str], cwd: Path, environ: dict[str, str], prompt: str
    ) -> bytes:
        scratch = environ["TMPDIR"]
        assert environ.get("CLAUDE_CODE_TMPDIR") == scratch
        assert scratch != str(tmp_path)
        assert len(os.fsencode(scratch)) <= 33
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

    monkeypatch.setenv("CLAUDE_CODE_TMPDIR", str(tmp_path))
    monkeypatch.setattr(seat_process, "call", called)
    seat = Seat(agent="claude", model="opus", effort="high")
    reply = seat_process.run(
        seat, tmp_path, brief, access=seat_command.Access(reach=REACH)
    )
    assert reply.text == "built"
    assert brief in sent[0]
    assert not corrections.typed(sent[0])
