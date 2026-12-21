"""The `session-start` hook records a task's session, also after `/clear` or compaction.
`where.task_folder` finds it by `LEM_TASK` or the agterm pane of a here shape. Append a
framed `SessionLine` in one write so writers never mix bytes. Restore the handoff after
compaction only for the task's session, never for a review round.

`start_mark` identifies the task in the transcript after its folder goes. A new conversation
clears the pane's questions (`open_lines`). Export `LEM_PLUGIN_ROOT` in `CLAUDE_ENV_FILE` for
the session's commands; after a reload `reloads.plugin_now` finds the new folder. Claude Code
appends at each start (`~/.claude/session-env/`, 2026-12-11), so keep the first
`LEM_PLUGIN_COMMIT` across compaction and resume. Hide the launch mark there too (`exports`):
the line's `launch` says the start is the task's own, never a process its commands start.

Plain stdout gives context. `systemMessage` warns the owner of an older app, a failed reload,
a launch mark it could not hide or another `lem` on the agent's PATH (Claude Code hooks
reference, read 2026-11-25).
"""

import os
import time

from lem.hooks import (
    open_lines,
    other,
    precompact,
    raw,
    reloads,
    start_mark,
    switch,
    where,
)

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

# The form of a line, `records.sessions.VERSION`, and the sources it may name.
VERSION = 1
SOURCES = ("startup", "resume", "clear", "compact", "fork")
SESSIONS = "sessions.jsonl"
SOURCE = "source"
# The mark of a seat's worker in its environment (`adapters/seat_process.py:environment`).
WORKER = "LEM_SEAT_WORKER"
# The launch mark that the task's launch line puts on its agent (`adapters/claude_launch.py`,
# `adapters/codex_launch.py`), and its one value.
LAUNCH = "LEM_LAUNCH"
MARKED = "1"
# The owner's line when a start saw the launch mark and could not hide it.
UNHIDDEN = (
    "Lem could not hide the launch mark of this session from its commands: CLAUDE_ENV_FILE did "
    "not take `export LEM_LAUNCH=''`. Lem does not take this start as the task's own session, "
    "so the owner's Inbox reply may miss it; the owner starts the session again."
)
# What `started` gives: the event it read (an empty one when it read none) and the task's context.
type Started = tuple[raw.Event, str]


def answer(environ: Mapping[str, str], behind: str | None) -> str:
    """The hook's whole work, and what it prints: the task's context, with the lines for the
    owner beside it when there are any."""
    hid = exports(environ)
    found, said = started(
        environ, read=reloads.folder_of(environ) is not None, launch=hid is True
    )
    untaken = reloads.line_of(found, environ, at_start=True)
    lines = [line for line in (behind, another_lem(environ), untaken) if line]
    if hid is False:
        lines.append(UNHIDDEN)
    return shown(lines, said) if lines else said


def exports(environ: Mapping[str, str]) -> bool | None:
    """Put the plugin's folder in `CLAUDE_ENV_FILE` for a plugin's session (`keep_root`), and hide
    a launch mark the start saw from the agent's commands: on Codex the launch line's policy hides
    it, on Claude Code `export LEM_LAUNCH=''` in that file, which each Bash command and each
    subagent's read. Whether the mark was hidden: False when that write failed, None for no mark."""
    plugin = environ.get("CLAUDE_PLUGIN_ROOT", "")
    target = environ.get("CLAUDE_ENV_FILE", "")
    if plugin:
        keep_root(target, plugin, environ)
    if environ.get(LAUNCH) != MARKED:
        return None
    if environ.get("LEM_AGENT") == "codex":
        return True
    hide = exported(LAUNCH, "").encode()
    return bool(target) and raw.append(target, hide)


def another_lem(environ: Mapping[str, str]) -> str | None:
    """The line of another `lem` first on the PATH of the agent's shell commands; None for
    none, and where that PATH cannot be known."""
    seen = agent_environ(environ)
    return None if seen is None else other.other_lem(seen, other.own_command())


def started(
    environ: Mapping[str, str], *, read: bool = False, launch: bool = False
) -> Started:
    """Take off the lines of an open of the pane when a new conversation starts there
    (`open_lines`), and put a task's session on record, its line marked by `launch`; the event
    and the context it gives, the session's mark first (`marked`). The event is read only for a
    pane that holds a line, a session that may be a task's, or when `read` asks for it (the
    folder of the reload records in Lem's home)."""
    pane_file = open_lines.file_of(environ)
    carries = where.may_carry(environ)
    found = raw.event() if pane_file or carries or read else {}
    if pane_file:
        open_lines.taken_off(pane_file, found, environ)
    context = recorded(found, environ, launch=launch) if carries else ""
    return found, marked(found, environ, context)


def marked(found: raw.Event, environ: Mapping[str, str], context: str) -> str:
    """The context of a start: in a checkout with Lem's state, the mark of the session first
    (`start_mark`), then `context`; elsewhere `context` alone. The checkout is the event's when
    it was read, else Claude Code's project or this process's own folder (`where.checkout_here`),
    so that a session with no task reads no event for its mark."""
    if where.checkout_here(found, environ) is None:
        return context
    return "\n\n".join(filter(None, (start_mark.mark(environ), context)))


def agent_environ(environ: Mapping[str, str]) -> Mapping[str, str] | None:
    """The environment whose PATH the agent's shell commands search: the hook's own in Claude
    Code, whose Bash tool inherits it; in Codex, whose hooks set `LEM_AGENT=codex`, the one
    Codex's shell tool builds (`codex_path`), None when it cannot be known."""
    if environ.get("LEM_AGENT") != "codex":
        return environ
    from lem.hooks import codex_path

    return codex_path.agent_environ(environ, os.path.realpath("."))


def shown(lines: list[str], said: str) -> str:
    """The lines for the owner as a `systemMessage`, and the task's context `said` beside them
    as the session's context."""
    import json

    message: dict[str, object] = {"systemMessage": "\n".join(lines)}
    if said.strip():
        message["hookSpecificOutput"] = {
            "hookEventName": "SessionStart",
            "additionalContext": said,
        }
    encoded = json.dumps(message, ensure_ascii=False)
    return f"{encoded}\n"


def recorded(
    found: raw.Event, environ: Mapping[str, str], *, launch: bool = False
) -> str:
    """Put the session of the event `found` on record in its task's folder (`framed`), and give
    the task's context after a compaction unless this is a review round; nothing for an input
    that is no SessionStart event, or when the folder does not take the line. Only a session
    that may be a task's (`where.may_carry`) comes here, so no other pays for `json`."""
    try:
        folder = task_of(found, environ)
    except OSError, ValueError:
        return ""
    frame = framed(found, folder, environ, launch=launch) if folder else None
    if folder is None or frame is None:
        return ""
    kept = raw.append(f"{folder}/{SESSIONS}", frame)
    compacted = raw.text(found, SOURCE) == "compact"
    if kept and compacted and not precompact.in_review(environ):
        return precompact.restored(folder)
    return ""


def task_of(found: raw.Event, environ: Mapping[str, str]) -> str | None:
    """The folder of the task of a SessionStart event; None for any other input."""
    if raw.text(found, "hook_event_name") != "SessionStart":
        return None
    return where.task_folder(found, environ)


def framed(
    found: raw.Event, folder: str, environ: Mapping[str, str], *, launch: bool = False
) -> bytes | None:
    """The framed line of the session the event names, for the task of `folder`, in the agterm
    session of `environ`, with `launch` when its start saw the launch mark and hid it; None when
    the event names no agent's session, no transcript, or a source of no known name."""
    line = {
        "v": VERSION,
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        SOURCE: raw.text(found, SOURCE),
        "agent": environ.get("LEM_AGENT", "claude"),
        "claude": raw.text(found, "session_id"),
        "transcript": raw.text(found, "transcript_path"),
        "task": folder.rpartition("/")[2],
    }
    if not all(line.values()) or line[SOURCE] not in SOURCES:
        return None
    import json

    pane = environ.get("AGTERM_SESSION_ID", "").strip() or None
    kept = {**line, "pane": pane, "child": child_of(environ), "launch": launch}
    seat = environ.get("LEM_SEAT", "").strip()
    if seat:
        kept["seat"] = seat
    return frame(json.dumps(kept, ensure_ascii=False).encode())


def child_of(environ: Mapping[str, str]) -> bool:
    """Whether the agent that starts is one that a task's session started under it: a review
    round's (`LEM_REVIEW`) or a seat's worker (`WORKER`), never the task's own session. It is the
    line's `child`, which only the reply's rule of an open of the release before reads: there no
    launch mark tells the task's own session from a helper (`reply_line.before`)."""
    return precompact.in_review(environ) or environ.get(WORKER) == "1"


def frame(encoded: bytes) -> bytes:
    """The framed line of the JSON `encoded`: a line end, the JSON and a line end."""
    return b"".join((b"\n", encoded, b"\n"))


def keep_root(target: str, plugin: str, environ: Mapping[str, str]) -> None:
    """Append `export LEM_PLUGIN_ROOT='PLUGIN'` to the file `target`, when one is named, and in
    the same write the commit of a build of `main` the session has no word of yet."""
    if not target:
        return
    lines = [exported("LEM_PLUGIN_ROOT", plugin)]
    commit = started_on(target, plugin, environ)
    if commit is not None:
        lines.append(exported(switch.STARTED, commit))
    raw.append(target, "".join(lines).encode())


def started_on(target: str, plugin: str, environ: Mapping[str, str]) -> str | None:
    """The commit of the build of `main` that the plugin's folder `plugin` is, by the real path
    of the link `current` at this hook, when the session has no `LEM_PLUGIN_COMMIT` yet: none
    in `environ` and none exported into the file `target` before; None for any other plugin,
    and for a session that has one."""
    if environ.get(switch.STARTED, "").strip():
        return None
    try:
        before = raw.read_bytes(target)
    except OSError:
        before = b""
    if f"export {switch.STARTED}=".encode() in before:
        return None
    return switch.build_of(plugin, environ)


def exported(name: str, said: str) -> str:
    """The line `export NAME='SAID'` for sh, with each quote of `said` kept."""
    quoted = said.replace("'", r"'\''")
    return f"export {name}='{quoted}'\n"
