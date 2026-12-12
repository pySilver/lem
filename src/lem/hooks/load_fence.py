"""The load fence: a test run of a task's agent goes through `lem fence`, which counts it.

The `reach` hook runs it in its own process before each Bash call that its rule lets through
(`PreToolUse`), in a task's session and in its subagents alike, and Lem's Codex plugin runs the
`reach` hook the same way before each Bash call (`hooks/codex.json`). It holds a call only in a
task's session: `LEM_TASK`, or the owner's own session while a task's shape runs there
(`where.task_folder`), which `hooks/run` knows by the file of a here shape in Lem's home; it
starts no Python without one of them. And it holds one only when a part of the command starts
with an entry of `[checks] tests` (`test_runs`) of the team's file that counts for the main
checkout, never the task's branch (`team_file`), and only on a machine that counts the places of
its test runs (`[load] slots` of Lem's home `machine.toml`, 1 when it names none, the gate's
`LOAD_SLOTS`), since the count holds only while each test run takes a place. With `slots = 0`
no count holds the test runs, and a call reads no team's file and no git. The machine's load
decides nothing here: the hook reads no load average and no `[load] start`.

On a machine that counts, each Bash call of a task's agent in a repository that uses Lem reads
the team's file with git, by the rules of `lem settings show` (`team_file`), in the runs that
`git_files` lists, two at the least, which take at most `git_files.GIT_WAIT` together. A read
that git cannot answer, or that Lem refuses (origin names no default branch while another branch
holds the file), raises, and the reach hook takes it as no fence: the call runs, and the next
`lem` command that reads the team's settings refuses with the fault, so the hook never holds the
command that repairs it.

A held call does not start: the reach hook prints Claude Code's deny, and its reason reaches the
agent as the call's result: one line, its own with `lem fence -- ` before each test part, which
waits for a place of the test runs in the gate's line, behind no landing. In every other case it
says nothing, and on any failure the reach hook takes it as nothing: the command runs.
"""

from lem.hooks import marker, raw, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

# The machine's places of each kind when `machine.toml` names none
# (`settings.machine.LOAD_SLOTS`).
LOAD_SLOTS = 1


def held(found: raw.Event, environ: Mapping[str, str]) -> str:
    """Claude Code's deny of the call of the event `found` when it is a test run of a task's
    agent on a machine that counts its places, with the line that waits; nothing for any other
    call."""
    if not where.may_carry(environ):
        return ""
    slots = slots_of(environ)
    if slots <= 0:
        return ""
    offer = offer_of(found, environ)
    if offer is None or not shaping(found, environ):
        return ""
    return denied(slots, offer)


def shaping(found: raw.Event, environ: Mapping[str, str]) -> bool:
    """Whether the call is of a task's session: `LEM_TASK`, or a here shape that the acts files
    give for this session and pane, read only for a call the fence would hold. A file of a here
    shape left behind holds nothing."""
    if where.slug_of(environ) is not None:
        return True
    return where.task_folder(found, environ) is not None


def slots_of(environ: Mapping[str, str]) -> int:
    """`[load] slots` of Lem's home `machine.toml`: `LOAD_SLOTS` when the file names none, when
    it is not there, or in a home of Lem 0.3; 0 for a relative XDG_CONFIG_HOME, which the app
    refuses; ValueError or TypeError for a file that does not read, or whose `load` or `slots`
    is of a kind the app refuses."""
    import tomllib

    home = marker.home_of(environ)
    if home is None:
        return 0
    try:
        body = raw.read_bytes(f"{home}/machine.toml") if marker.has(home) else b""
    except FileNotFoundError:
        body = b""
    load = tomllib.loads(body.decode()).get("load", {})
    if not isinstance(load, dict):
        raise TypeError(f"load is {load!r}, not a table")
    slots = load.get("slots", LOAD_SLOTS)
    if isinstance(slots, bool) or not isinstance(slots, int):
        raise TypeError(f"load.slots is {slots!r}, not a whole number")
    return slots


def offer_of(found: raw.Event, environ: Mapping[str, str]) -> str | None:
    """The Bash line of the event with `lem fence -- ` before each test run in it; None for an
    event of another kind, outside a repository that uses Lem, or with no test run. Its modules
    are imported here, for a Bash call only: on a machine that counts no place, and for any other
    event, the hook pays none of them."""
    command = command_of(found)
    checkout = where.checkout_here(found, environ) if command else None
    if checkout is None:
        return None
    from lem.hooks import team_file, test_runs

    entries = test_runs.entries_of(tests_of(team_file.team_text(checkout)))
    return test_runs.offered(command, entries) if entries else None


def command_of(found: raw.Event) -> str:
    """The command of a `PreToolUse` event of Bash; an empty text for any other event."""
    if raw.text(found, "hook_event_name") != "PreToolUse":
        return ""
    if raw.text(found, "tool_name") != "Bash":
        return ""
    given = found.get("tool_input")
    return raw.text(given, "command") if isinstance(given, dict) else ""


def tests_of(text: bytes | None) -> object:
    """The list `[checks] tests` of a text of the team's file; an empty one when it has
    none."""
    import tomllib

    checks = tomllib.loads((text or b"").decode()).get("checks", {})
    return checks.get("tests", []) if isinstance(checks, dict) else []


def denied(slots: int, offer: str) -> str:
    """Claude Code's deny of the call, whose reason the agent reads: the line to run instead,
    and that it waits for a place of the test runs, never for the load."""
    import json

    reason = (
        f"Lem counts the test runs of this machine ({slots} at one time), so a test run of a "
        f"task's agent goes through `lem fence -- `: run `{offer}`. It waits for a place of "
        "the test runs, behind no landing, then gives the test's own "
        "output and exit code; past 30 minutes Lem stops the test, and the exit is 124. "
        "When it may wait, run it as a background command and work on "
        "meanwhile; a stop of the background command ends the wait."
    )
    decision = {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }
    return json.dumps({"hookSpecificOutput": decision}, ensure_ascii=False)
