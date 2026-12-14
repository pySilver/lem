"""The reach hook's line of the plugin, `hooks/run reach`, as Claude Code runs it before a tool's
call (`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 4; criteria 14
and 15), when the guard itself fails: an app that exits with an error, one that prints no JSON
object, and no app at all. A builder's command in the owner's name is still refused, whatever
the JSON's spacing; every other call goes through, with a warning to the person
(`systemMessage`) and to the agent (`additionalContext`). In a session that holds no task, the
line starts no app and says nothing.

Criterion 4 of `docs/plans/2026-12-12-every-agent-held-to-owner-word.md`: on a fault, a command
in the owner's name is refused to every agent the session started (its event's `agent_id`),
whatever its type, and the session's own agent under a name goes through with the warning.

Criterion 1 of `docs/plans/2026-12-14-start-again-with-what-was-learned.md` (task 4): on a fault,
`lem task again`, his start again of a task, is refused to a builder in any form too."""

import json
import subprocess
import tempfile
from typing import TYPE_CHECKING, Any

from hooks.claude_code import claude_environ
from hooks.test_manifest import LINE, app

if TYPE_CHECKING:
    from pathlib import Path

# The selector of the plugin's one `PreToolUse` entry once task 4 is built.
REACH = "reach"
SLUG = "gift-note-in-export"
TIP = "4f2a91c" + "0" * 33


def faulty(tmp_path: Path) -> dict[str, str]:
    """Each way the guard fails, by its name: the `LEM_HOOK_BIN` of an app that exits 3, of
    one that prints no JSON object, and of no app."""
    return {
        "exits": str(app(tmp_path / "exits", "echo half; exit 3")),
        "no json": str(app(tmp_path / "garbled", "echo 'not json'")),
        "missing": str(tmp_path / "missing" / "lem-hook"),
    }


def called(
    command: str, agent: str | None, *, spaced: bool = False, started: bool = True
) -> bytes:
    """The `PreToolUse` event of a Bash call in the task's worktree, by the subagent `agent`;
    `spaced` writes its JSON with other spacing, as another Claude Code may. With `started`
    False, `agent` is the name the session's own agent runs under: `agent_type` with no
    `agent_id`."""
    found: dict[str, Any] = {
        "session_id": "5f0c1e9a",
        "cwd": f"/repo/.lem/worktrees/{SLUG}",
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command},
    }
    if agent is not None:
        found["agent_type"] = agent
        if started:
            found["agent_id"] = "a1b2c3"
    if spaced:
        return json.dumps(found, indent=2, separators=(" , ", " : ")).encode()
    return json.dumps(found).encode()


def ran(stdin: bytes, **environ: str) -> subprocess.CompletedProcess[bytes]:
    """The manifest's reach line of a task's session, run as Claude Code runs it."""
    return subprocess.run(
        ["/bin/sh", "-c", LINE.format(REACH)],
        input=stdin,
        env=claude_environ(environ),
        cwd=tempfile.gettempdir(),
        capture_output=True,
        timeout=30,
        check=False,
    )


def shown_of(done: subprocess.CompletedProcess[bytes]) -> dict[str, Any]:
    """The one JSON object the line printed, exit 0; an empty one for no output."""
    assert done.returncode == 0, done
    if not done.stdout.strip():
        return {}
    found = json.loads(done.stdout)
    assert isinstance(found, dict), done
    return found


def decision(shown: dict[str, Any]) -> str | None:
    """The deny, or None."""
    return (shown.get("hookSpecificOutput") or {}).get("permissionDecision")


def test_criterion_14_a_builders_command_in_his_name_is_refused_when_the_guard_fails(
    tmp_path: Path,
) -> None:
    in_his_name = (
        f'lem land merge {SLUG} --by owner --tip {TIP} --typed "ok, merge it please"',
        f"lem decisions log {SLUG} --by owner --breaker 1 --what W --chose C --why Y",
        f"lem ask took {SLUG} --inbox msg_2",
    )
    # Lem's own option before the noun, a path to Lem, and his page answer as the proof.
    other_forms = (
        f'lem --repo /repo land merge {SLUG} --by owner --tip {TIP} --typed "ok"',
        f".venv/bin/lem land answer {SLUG} --round 3 merge",
        f"lem criteria approve {SLUG} --shown D --question Q --source page",
        f"cd /repo\nlem land merge {SLUG} --by owner",
        f"cd /repo &&\tlem\tland merge {SLUG} --by\towner",
        f"cd /repo &&\rlem land merge {SLUG} --by owner",
        # The end of the owner's repair at the merge call, which takes no proof.
        f'lem land repair {SLUG} --none "the legend shows once already"',
        f"lem --repo /repo task again {SLUG} --reply msg_2",
    )
    for name, hook in faulty(tmp_path).items():
        for command in in_his_name:
            for agent in ("lem:lem-builder", "lem-builder"):
                for spaced in (False, True):
                    stdin = called(command, agent, spaced=spaced)
                    shown = shown_of(ran(stdin, LEM_HOOK_BIN=hook))
                    assert decision(shown) == "deny", (name, command, agent, shown)
        for command in other_forms:
            shown = shown_of(ran(called(command, "lem-builder"), LEM_HOOK_BIN=hook))
            assert decision(shown) == "deny", (name, command, shown)
    # The app answers its own fault with the same match (`reach.faulted`).
    from lem.hooks import reach_owner

    for command in (*in_his_name, *other_forms):
        text = called(command, "lem:lem-builder", spaced=True).decode()
        assert reach_owner.matched(text), command


def test_criterion_15_when_the_guard_fails_another_call_runs_with_a_warning(
    tmp_path: Path,
) -> None:
    calls = (
        ("ls src", "lem:lem-builder"),
        (f"lem criteria approve {SLUG} --file criteria.md --alone", "lem:lem-builder"),
        (f"git -C /repo/.lem/worktrees/{SLUG} status", None),
        (
            f'lem land merge {SLUG} --by owner --tip {TIP} --typed "ok, merge it please"',
            None,
        ),
    )
    # The session's own agent under a builder's name (`claude --agent lem-builder`).
    own = called(calls[-1][0], "lem-builder", started=False)
    for name, hook in faulty(tmp_path).items():
        stdins = [called(command, agent) for command, agent in calls]
        for stdin in (*stdins, own):
            shown = shown_of(ran(stdin, LEM_HOOK_BIN=hook))
            assert decision(shown) != "deny", (name, stdin, shown)
            assert shown.get("systemMessage"), (name, stdin, shown)
            specific = shown.get("hookSpecificOutput") or {}
            assert specific.get("additionalContext"), (name, stdin, shown)
    mark = tmp_path / "started"
    marking = app(tmp_path / "marking", f"touch '{mark}'; echo '{{}}'")
    stdin = called("git push origin main", "lem:lem-builder")
    done = ran(stdin, LEM_HOOK_BIN=str(marking), LEM_TASK="")
    assert (done.returncode, done.stdout, done.stderr) == (0, b"", b"")
    assert not mark.exists()


def test_criterion_4_every_helpers_command_in_his_name_is_refused_when_the_guard_fails(
    tmp_path: Path,
) -> None:
    in_his_name = (
        f"lem decisions log {SLUG} --by owner --breaker 1 --what W --chose C --why Y",
        f'lem land merge {SLUG} --by owner --tip 4f2a91c --typed "Yes."',
        # A quoted path with spaces, to the repository and to Lem itself.
        (
            f'lem --repo "/Users/dev/Client Work/Acme Shop Team" land answer {SLUG} --round 3 '
            'merge --typed "Yes."'
        ),
        (
            f'"/Users/dev/Client Work/.venv/bin/lem" land answer {SLUG} --round 3 merge '
            '--typed "Yes."'
        ),
    )
    # A tester, a writer, an agent of the dialectic and an agent Lem never heard of.
    helpers = ("lem:lem-tester", "lem:lem-writer", "general-purpose", "release-helper")
    for name, hook in faulty(tmp_path).items():
        for command in in_his_name:
            for agent in helpers:
                for spaced in (False, True):
                    stdin = called(command, agent, spaced=spaced)
                    shown = shown_of(ran(stdin, LEM_HOOK_BIN=hook))
                    assert decision(shown) == "deny", (name, command, agent, shown)
