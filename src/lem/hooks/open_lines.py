"""The lines of an open that a new conversation of their pane takes off, at the session-start hook,
on the standard library only (`docs/plans/2026-12-13-shape-question-waits-on-the-board.md`,
criterion 5).

A line of an open waits in the file of its pane, `.lem/state/lines/SESSION.PANE.json` of the main
checkout (`store/open_lines.py`), by the agterm session (`AGTERM_SESSION_ID`) and the pane's stable
token (`AGTERM_PANE_ID`), with the conversation of the agent that asked it (`conversation`, as
`app/sessions/identity.current` names it). A conversation that starts in that pane asks none of
those lines: a `/clear`, the agent quit and started again, a resume of another conversation, a
fork. So each start of a conversation that is not the one on record removes the pane's file. A
compaction goes on with the same conversation and removes nothing, nor does a start whose event
names no conversation. A file that does not read, or that names no conversation, goes at any other
start. The hook reads the event only when the pane has a file, so a session with no line pays
two `os.access` calls, and imports `pathlib` only for a removal; under the tests it removes no
file outside the run's root (`hooks.fence`).
"""

import os

from lem.hooks import fence, raw, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

LINES = "lines"
SUFFIX = ".json"
# The variables of agterm that name the session and the pane's stable token.
SESSION = "AGTERM_SESSION_ID"
PANE_ID = "AGTERM_PANE_ID"
# The start that goes on with the conversation it had.
GOES_ON = "compact"
# The letters of an agterm id or a pane's token, as a part of the file's name
# (`store/open_lines.TOKEN`).
LETTERS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-")


def file_of(environ: Mapping[str, str]) -> str | None:
    """The file of the lines of the pane the hook runs in, in the state of the main checkout of
    Claude Code's project folder (else of this process's folder); None when agterm names no such
    pane, or the pane has no file."""
    session = environ.get(SESSION, "").strip()
    token = environ.get(PANE_ID, "").strip()
    if not (session and token and set(session + token) <= LETTERS):
        return None
    checkout = where.checkout_here({}, environ)
    if checkout is None:
        return None
    folder = f"{checkout}/{where.STATE}/{LINES}"
    path = f"{folder}/{session}.{token}{SUFFIX}"
    return path if os.access(path, os.F_OK) else None


def taken_off(path: str, found: raw.Event, environ: Mapping[str, str]) -> bool:
    """Remove the pane's file `path` when the SessionStart event `found` starts another
    conversation than the one on record; whether it went."""
    if raw.text(found, "hook_event_name") != "SessionStart":
        return False
    starting = conversation_of(found, environ)
    if starting is None or raw.text(found, "source") == GOES_ON:
        return False
    if asked_by(path) == starting or not fence.inside(path):
        return False
    from pathlib import Path

    try:
        Path(path).unlink()
    except OSError:
        return False
    return True


def conversation_of(found: raw.Event, environ: Mapping[str, str]) -> str | None:
    """The conversation the event starts, as `identity.current` names it: Claude Code's
    session id, or the agent of `LEM_AGENT` and its id (`codex:ID`); None when it names none."""
    session = raw.text(found, "session_id")
    if not session:
        return None
    agent = environ.get("LEM_AGENT", "claude")
    return session if agent == "claude" else f"{agent}:{session}"


def asked_by(path: str) -> str | None:
    """The conversation the pane's file `path` keeps; None when it names none or does not
    read."""
    import json

    try:
        kept = json.loads(raw.read_bytes(path))
    except OSError, ValueError:
        return None
    named = kept.get("conversation") if isinstance(kept, dict) else None
    return named if isinstance(named, str) else None
