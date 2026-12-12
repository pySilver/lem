"""A task's session as the reach hook sees it (`docs/plans/2026-12-11-owner-word-and-builder-reach-
held-in-code.md`, task 4): the main checkout `MAIN` of a workspace with Lem set up, the task
`gift-note-in-export` with its worktree and its folder, another task's worktree, and one call
of an agent of that session, given to the hook's dispatcher in this process as Claude Code gives
it: `main.run` with the selector of the plugin's one `PreToolUse` entry, the call's event on its
standard input, and the session's environment (`LEM_TASK`, and `CLAUDE_PROJECT_DIR`, the folder
`lem session open` started the session in).

No git runs here: the checkout's `.git` is a folder, and git's settings are none of the
machine's (`GIT_CONFIG_GLOBAL` an empty file, no system file), so that the rule's read of
`rebase.updateRefs` finds it unset. The cases of that setting are on real git, in
`tests/contract/test_update_refs.py`.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from fakes.records import record
from lem.hooks import main
from lem.store import places, tasks
from unit.task.spaces import workspace

if TYPE_CHECKING:
    import pytest

# The plugin's manifest, whose one `PreToolUse` entry names the selector each call runs.
MANIFEST = Path(__file__).resolve().parents[3] / "hooks" / "hooks.json"
# Lem's hooks for Codex, whose one `PreToolUse` entry runs the same selector.
CODEX_MANIFEST = MANIFEST.with_name("codex.json")
SLUG = "gift-note-in-export"
OTHER = "invoice-dates"
BRANCH = "fix/gift-note"
BUILDER = "lem:lem-builder"


@dataclass(frozen=True)
class Session:
    """The main checkout, the task's worktree and folder, and another task's worktree."""

    main: Path
    home: Path

    @property
    def worktree(self) -> Path:
        return self.main / ".lem" / "worktrees" / SLUG

    @property
    def other(self) -> Path:
        return self.main / ".lem" / "worktrees" / OTHER

    @property
    def folder(self) -> Path:
        return self.main / ".lem" / "state" / "tasks" / SLUG

    def environ(self) -> dict[str, str]:
        """The environment of a hook of the task's session."""
        import os

        return {
            **os.environ,
            "LEM_TASK": SLUG,
            "CLAUDE_PROJECT_DIR": str(self.main),
            "GIT_CONFIG_GLOBAL": str(self.home / "gitconfig"),
            "GIT_CONFIG_NOSYSTEM": "1",
        }


def session(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Session:
    """The task's session in `tmp_path`: its main checkout with the task on record, on its
    branch, and the two worktrees as folders."""
    main_checkout = tmp_path.resolve() / "repo"
    space = workspace(main_checkout)
    tasks.create(space.state, record(SLUG, status="building", branch=BRANCH))
    tasks.create(space.state, record(OTHER, status="building", branch="fix/dates"))
    home = tmp_path.resolve() / "home"
    home.mkdir()
    (home / "gitconfig").write_text("")
    made = Session(main=main_checkout, home=home)
    for tree in (made.worktree, made.other):
        (tree / "src").mkdir(parents=True)
        kept = main_checkout / ".git" / "worktrees" / tree.name
        kept.mkdir(parents=True)
        (kept / "commondir").write_text("../..\n")
        (kept / "gitdir").write_text(f"{tree}/.git\n")
        (tree / ".git").write_text(f"gitdir: {kept}\n")
    assert places.task_folder(space.state, SLUG) == made.folder
    for name, value in made.environ().items():
        if name.startswith(("GIT_CONFIG", "CLAUDE_PROJECT", "LEM_TASK")):
            monkeypatch.setenv(name, value)
    return made


def bash(command: str, cwd: Path, agent: str | None = None) -> dict[str, Any]:
    """The `PreToolUse` event of a Bash call in the folder `cwd`, by the subagent `agent`
    (None for the session's own agent, whose event names none)."""
    return event("Bash", {"command": command, "description": "a call"}, cwd, agent)


def edit(
    tool: str, path: Path | str, cwd: Path, agent: str | None = None
) -> dict[str, Any]:
    """The `PreToolUse` event of an edit tool's call on the file `path`."""
    key = "notebook_path" if tool == "NotebookEdit" else "file_path"
    given: dict[str, object] = {key: str(path)}
    if tool == "Write":
        given["content"] = "x = 1\n"
    elif tool == "MultiEdit":
        given["edits"] = [{"old_string": "a", "new_string": "b"}]
    elif tool == "NotebookEdit":
        given["new_source"] = "x = 1"
    else:
        given.update(old_string="a", new_string="b")
    return event(tool, given, cwd, agent)


def patch(text: str, cwd: Path) -> dict[str, Any]:
    """The `PreToolUse` event of a Codex lead's `apply_patch` call in the folder `cwd`, as
    Codex gives it: the tool's own name and the patch's text as `command`
    (`codex-rs/core/src/tools/handlers/apply_patch.rs`, `pre_tool_use_payload`, and the fields
    of `codex-rs/hooks/src/schema.rs`, `PreToolUseCommandInput`, at rust-v0.176.1)."""
    return {
        "session_id": "019b0c1e-9a7b-7d2c-8e9a-1f0d2b3c4e5f",
        "turn_id": "019b0c1e-9a7b-7d2c-8e9a-1f0d2b3c4e60",
        "transcript_path": None,
        "cwd": str(cwd),
        "hook_event_name": "PreToolUse",
        "model": "gpt-6.2-sol",
        "permission_mode": "bypassPermissions",
        "tool_name": "apply_patch",
        "tool_input": {"command": f"*** Begin Patch\n{text}\n*** End Patch\n"},
        "tool_use_id": "call_01",
    }


def codex_environ(made: Session) -> dict[str, str]:
    """The environment of a hook of a Codex lead's session: Lem's Codex hooks set
    `LEM_AGENT=codex`, and Codex sets no `CLAUDE_PROJECT_DIR`, so the main checkout is the
    event's `cwd`, the folder `lem session open` started Codex in."""
    found = {**made.environ(), "LEM_AGENT": "codex"}
    found.pop("CLAUDE_PROJECT_DIR")
    return found


def codex_pre_tool_use() -> tuple[str, str]:
    """The matcher and the selector of the one `PreToolUse` entry of Lem's Codex hooks."""
    import shlex

    (entry,) = json.loads(CODEX_MANIFEST.read_text())["hooks"]["PreToolUse"]
    (hook,) = entry["hooks"]
    words = shlex.split(hook["command"])
    at = next(at for at, word in enumerate(words) if word.endswith("hooks/run"))
    return entry["matcher"], words[at + 1]


def event(
    tool: str, given: dict[str, object], cwd: Path, agent: str | None
) -> dict[str, Any]:
    """One `PreToolUse` event, in the fields Claude Code gives a hook (its hooks reference,
    read 2026-12-11), with `agent_id` and `agent_type` for a subagent's call."""
    found: dict[str, Any] = {
        "session_id": "5f0c1e9a-7b2d-4c3e-9a1f-0d2b3c4e5f60",
        "transcript_path": "/claude/projects/-repo/5f0c1e9a.jsonl",
        "cwd": str(cwd),
        "permission_mode": "default",
        "hook_event_name": "PreToolUse",
        "tool_name": tool,
        "tool_input": given,
        "tool_use_id": "toolu_01",
    }
    if agent is not None:
        found.update(agent_id="a1b2c3", agent_type=agent)
    return found


def answered(
    monkeypatch: pytest.MonkeyPatch,
    made: Session,
    found: dict[str, Any],
    environ: dict[str, str] | None = None,
    selector: str | None = None,
) -> dict[str, Any]:
    """What the hook answers the call `found` in the session's environment, or in `environ`,
    by the selector of the plugin's `PreToolUse` entry, or by `selector`: its JSON object, or
    an empty one for no output, as `lem-hook` gives it when the hook fails too."""
    import sys

    path = made.home / "event.json"
    path.write_text(json.dumps(found))
    with path.open() as stdin:
        monkeypatch.setattr(sys, "stdin", stdin)
        try:
            said = main.run(selector or pre_tool_use(), environ or made.environ())
        except main.FAILURES:
            # `lem-hook` (`main.main`) prints nothing when its hook fails, so Claude Code
            # reads no answer.
            said = ""
    if not said.strip():
        return {}
    shown = json.loads(said)
    assert isinstance(shown, dict), said
    return shown


def pre_tool_use() -> str:
    """The selector of the manifest's one `PreToolUse` entry, the word after `hooks/run` in its
    command: what Claude Code runs before each Bash and edit call, on the base too."""
    import shlex

    (entry,) = json.loads(MANIFEST.read_text())["hooks"]["PreToolUse"]
    (hook,) = entry["hooks"]
    words = shlex.split(hook["command"])
    at = next(at for at, word in enumerate(words) if word.endswith("hooks/run"))
    return words[at + 1]


def decision(shown: dict[str, Any]) -> str | None:
    """The hook's decision on the call: `deny`, or None when it lets the call through."""
    specific = shown.get("hookSpecificOutput") or {}
    return specific.get("permissionDecision")


def reason(shown: dict[str, Any]) -> str:
    """The reason the agent reads with a deny."""
    specific = shown.get("hookSpecificOutput") or {}
    return str(specific.get("permissionDecisionReason", ""))
