"""The `load-fence` hook: a test run of a task's agent does not start while the machine is loaded.

Claude Code runs it before each Bash call (`PreToolUse`, matcher `Bash`), in a task's session and
in its subagents alike. It holds a call only in a task's session (`LEM_TASK`; `hooks/run` starts
no Python without it), only while the load average of the last minute, rounded as the load gate
rounds it (`checks_gate.load_now`), is at or above `[load] start` of Lem's home `machine.toml`
(40 when it names none, the gate's `LOAD_START`; 0 is no fence), and only when a part of the
command starts with an entry of `[checks] tests` (`test_runs`) of the team's file that counts for
the main checkout, never the task's branch (`team_file`). The number and the load are read first,
so a call below the number reads no event, no team's file and no git.

A held call does not start: the hook prints Claude Code's deny, and its reason reaches the agent
as the call's result: the load, the number, and its own line with `lem fence -- ` before each
test part, which waits in the load gate's line in the background, behind the landings that wait.
In every other case, and on any failure, it prints nothing, and the command runs.
"""

import os

from lem.hooks import marker, raw, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

# The load gate's number when `machine.toml` names none (`settings.machine.LOAD_START`).
LOAD_START = 40.0


def answer(environ: Mapping[str, str], behind: str | None) -> str:
    """Claude Code's deny of a test run of a task's agent at a high load, with the line that
    waits; nothing for any other call."""
    if where.slug_of(environ) is None:
        return ""
    start = start_of(environ)
    load = load_now()
    if start <= 0 or load < start:
        return ""
    offer = offer_of(raw.event(), environ)
    return denied(load, start, offer) if offer else ""


def start_of(environ: Mapping[str, str]) -> float:
    """`[load] start` of Lem's home `machine.toml`: `LOAD_START` when the file names none, is
    not there, or is in a home of Lem 0.3; 0 for a relative XDG_CONFIG_HOME, which the app
    refuses; ValueError or TypeError for a file that does not read."""
    import tomllib

    home = marker.home_of(environ)
    if home is None:
        return 0
    try:
        body = raw.read_bytes(f"{home}/machine.toml") if marker.has(home) else b""
    except FileNotFoundError:
        body = b""
    load = tomllib.loads(body.decode()).get("load", {})
    start = load.get("start", LOAD_START) if isinstance(load, dict) else LOAD_START
    if isinstance(start, bool) or not isinstance(start, int | float):
        raise TypeError(f"load.start is {start!r}, not a number")
    return float(start)


def load_now() -> float:
    """The machine's load average of the last minute, as the load gate reads it."""
    return round(os.getloadavg()[0], 1)


def offer_of(found: raw.Event, environ: Mapping[str, str]) -> str | None:
    """The Bash line of the event with `lem fence -- ` before each test run in it; None for an
    event of another kind, outside a repository that uses Lem, or with no test run. Its modules
    are imported here, at a high load only: below the number, the hook pays none of them."""
    from lem.hooks import team_file, test_runs

    command = command_of(found)
    checkout = where.checkout_here(found, environ)
    if not command or checkout is None:
        return None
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


def denied(load: float, start: float, offer: str) -> str:
    """Claude Code's deny of the call, whose reason the agent reads: the load, the number, and
    the line that waits in the background."""
    import json

    above = "above" if load > start else "at"
    reason = (
        f"The load is {load:g}, {above} {start:g}, so Lem's load fence held this test run. "
        f"The same test can wait in the background as `{offer}`: it starts once the load is "
        f"below {start:g}, after the landings that wait, and gives the test's own output and "
        "exit code. Run that line as a background command and work on meanwhile; a stop of the "
        "background command ends the wait."
    )
    decision = {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }
    return json.dumps({"hookSpecificOutput": decision}, ensure_ascii=False)
