"""The load fence: a test run of a task's agent goes through `lem fence`, which counts it.

The `reach` hook runs it in its own process before each Bash call that its rule lets through
(`PreToolUse`), in a task's session and in its subagents alike. It holds a call only in a task's
session (`LEM_TASK`; `hooks/run` starts no Python without it), and only when a part of the
command starts with an entry of `[checks] tests` (`test_runs`) of the team's file that counts for
the main checkout, never the task's branch (`team_file`). On a machine that counts the places of
its test runs (`[load] slots` of Lem's home `machine.toml`, 2 when it names none, the gate's
`LOAD_SLOTS`), it holds such a call at any load, since the count holds only while each test run
takes a place. With `slots = 0` it holds one only while the load average of the last minute,
rounded as the load gate rounds it (`checks_gate.load_now`), is at or above `[load] start` (40
when it names none, the gate's `LOAD_START`; 0 is no fence). With neither, a call reads no team's
file and no git.

With either, each Bash call of a task's agent in a repository that uses Lem reads the team's file
with git, by the rules of `lem settings show` (`team_file`), in the runs that `git_files` lists,
two at the least, which take at most `git_files.GIT_WAIT` together. A read that git cannot
answer, or that Lem refuses (origin names no default branch while another branch holds the
file), raises, and the reach hook takes it as no fence: the call runs, and the next `lem` command
that reads the team's settings refuses with the fault, so the hook never holds the command that
repairs it.

A held call does not start: the reach hook prints Claude Code's deny, and its reason reaches the
agent as the call's result: one line, its own with `lem fence -- ` before each test part, which
waits for a place of the test runs in the gate's line, behind no landing. In every other case it
says nothing, and on any failure the reach hook takes it as nothing: the command runs.
"""

import os

from lem.hooks import marker, raw, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

# The load gate's number and the machine's places when `machine.toml` names none
# (`settings.machine.LOAD_START` and `LOAD_SLOTS`).
LOAD_START = 40.0
LOAD_SLOTS = 2


def held(found: raw.Event, environ: Mapping[str, str]) -> str:
    """Claude Code's deny of the call of the event `found` when it is a test run of a task's
    agent on a machine that counts its places or at a high load, with the line that waits;
    nothing for any other call."""
    if where.slug_of(environ) is None:
        return ""
    start, slots = levels_of(environ)
    load = load_now()
    if slots <= 0 and (start <= 0 or load < start):
        return ""
    offer = offer_of(found, environ)
    return denied(load, start, slots, offer) if offer else ""


def levels_of(environ: Mapping[str, str]) -> tuple[float, int]:
    """`[load] start` and `slots` of Lem's home `machine.toml`: `LOAD_START` and `LOAD_SLOTS`
    for what the file names not, when it is not there, or in a home of Lem 0.3; 0 and 0 for a
    relative XDG_CONFIG_HOME, which the app refuses; ValueError or TypeError for a file that
    does not read, or whose `load`, `start` or `slots` is of a kind the app refuses."""
    import tomllib

    home = marker.home_of(environ)
    if home is None:
        return 0, 0
    try:
        body = raw.read_bytes(f"{home}/machine.toml") if marker.has(home) else b""
    except FileNotFoundError:
        body = b""
    load = tomllib.loads(body.decode()).get("load", {})
    if not isinstance(load, dict):
        raise TypeError(f"load is {load!r}, not a table")
    start = load.get("start", LOAD_START)
    slots = load.get("slots", LOAD_SLOTS)
    if isinstance(start, bool) or not isinstance(start, int | float):
        raise TypeError(f"load.start is {start!r}, not a number")
    if isinstance(slots, bool) or not isinstance(slots, int):
        raise TypeError(f"load.slots is {slots!r}, not a whole number")
    return float(start), slots


def load_now() -> float:
    """The machine's load average of the last minute, as the load gate reads it."""
    return round(os.getloadavg()[0], 1)


def offer_of(found: raw.Event, environ: Mapping[str, str]) -> str | None:
    """The Bash line of the event with `lem fence -- ` before each test run in it; None for an
    event of another kind, outside a repository that uses Lem, or with no test run. Its modules
    are imported here, for a Bash call only: on a machine that counts no place and below the
    number, and for any other event, the hook pays none of them."""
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


def denied(load: float, start: float, slots: int, offer: str) -> str:
    """Claude Code's deny of the call, whose reason the agent reads: the line to run instead,
    and what it waits for."""
    import json

    if slots > 0:
        held = f"Lem counts the test runs of this machine ({slots} at one time)"
        waits = "for a place"
    else:
        above = "above" if load > start else "at"
        held = f"The load is {load:g}, {above} {start:g}"
        waits = f"until the load is below {start:g}"
    reason = (
        f"{held}, so a test run of a task's agent goes through `lem fence -- `: run "
        f"`{offer}`. It waits {waits}, behind no landing, then gives the test's own "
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
