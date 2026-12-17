"""The `session-start` hook: a task's Claude Code session on record, and the plugin's folder for
the session's commands.

A task's session has `LEM_TASK=SLUG` from its launch line (`lem session open`). For it, the hook
appends, whatever the versions of the plugin and the app, one framed line to
`tasks/SLUG/sessions.jsonl` (the design's part 3): a line end, the JSON of
`records.sessions.SessionLine` and a line end, in one write on a file opened to append, so that
two writers never mix their bytes. The line says what the hook saw: the Claude Code session
(`session_id`), its transcript (`transcript_path`), the source, and the agterm session it runs in
(`AGTERM_SESSION_ID`); the agent, `codex` where Codex's hooks set `LEM_AGENT`, else `claude`;
and the seat a Codex lead's launch line names in `LEM_SEAT`, which the criteria read on the
session's own family takes its model from (Claude Code's line names none, and its line has no
`seat`). A hook never writes `task.json` and never waits on a lock. Under the
tests it appends no line to a task folder outside the run's root (`hooks.fence`, through
`where.task_folder`). After a compaction it gives the task's record and handoff
(`precompact.restored`) to the task's session, never to a review round. The owner's own
session, while a task's shape runs there, is that task's session too: it has no `LEM_TASK`, and
`where.task_folder` finds its task by its agterm session and pane (`hooks.here`), so its
`/clear`, compaction and resume go on record as a task's session's do.

At each start of every session in a checkout with Lem's state, its context begins with the mark
of `start_mark`: one line that names the task `LEM_TASK` names, or says that the session holds
no task (the owner's own session of a here shape too, which has no `LEM_TASK`). The agent keeps
it in the session's transcript, where it names the session's task after the task's folder is
gone (`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`, task 4).

In every session whose agterm pane holds a line of an open that waits, a start of another
conversation than the one that asked it takes the line off (`open_lines`): a `/clear`, or the
agent started again in that pane, asks none of it.

In every session it appends `export LEM_PLUGIN_ROOT=...` to the file `CLAUDE_ENV_FILE` names, which
the session's Bash tool runs before each command, so that a `lem` of that session knows the plugin
it loaded (for the older app's line after a usage error, `cli/older_app.py`). A reload fires no
SessionStart, so after one that export still names the start's folder, and that `lem` takes the
folder the reload loaded from the session's record in Lem's home (`reloads.plugin_now`). Where the
plugin is the link `current` of Lem's own build of `main` (`switch.py`) and the session has no
`LEM_PLUGIN_COMMIT` yet, neither from its launch line nor from an earlier start in that file, it
appends the commit that link names now: the launch line of `lem session open` writes it first, and
a launch line that does not go through it (the plan talk's pair, the brainstorm's companion) sets
it empty. Claude Code keeps that file for the session and appends to it at each start (seen in
`~/.claude/session-env/`, 2026-12-11), so a compaction or a resume never writes a newer commit over
the one the session started on. And it says, as a `systemMessage` shown to the owner, the older
app's line when this app is behind the plugin (`versions.older_app`, given by `main.run`; a plugin
behind the app says nothing, since the session goes on and takes the new release at a reload or at
its next phase), the line of a reload of the plugin that loaded a copy with no module to check in
(`reloads.py`, read only where Lem's home holds the folder of the reload records), and the line
of another `lem` first on the PATH (`other.py`): the hook's own PATH
in Claude Code, whose Bash tool inherits it, and in Codex the PATH Codex's shell tool gives the
agent (`codex_path.py`), with no line when that PATH cannot be known. Claude Code's hooks
reference, read 2026-11-25: a SessionStart hook's plain stdout is context for Claude, and
`systemMessage` of its JSON is a warning shown to the user.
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
# What `started` gives: the event it read (an empty one when it read none) and the task's context.
type Started = tuple[raw.Event, str]


def answer(environ: Mapping[str, str], behind: str | None) -> str:
    """The hook's whole work, and what it prints: the task's context, with the lines for the
    owner beside it when there are any."""
    plugin = environ.get("CLAUDE_PLUGIN_ROOT", "")
    if plugin:
        keep_root(environ.get("CLAUDE_ENV_FILE", ""), plugin, environ)
    found, said = started(environ, read=reloads.folder_of(environ) is not None)
    untaken = reloads.line_of(found, environ, at_start=True)
    lines = [line for line in (behind, another_lem(environ), untaken) if line]
    return shown(lines, said) if lines else said


def another_lem(environ: Mapping[str, str]) -> str | None:
    """The line of another `lem` first on the PATH of the agent's shell commands; None for
    none, and where that PATH cannot be known."""
    seen = agent_environ(environ)
    return None if seen is None else other.other_lem(seen, other.own_command())


def started(environ: Mapping[str, str], *, read: bool = False) -> Started:
    """Take off the lines of an open of the pane when a new conversation starts there
    (`open_lines`), and put a task's session on record; the event and the context it gives,
    the session's mark first (`marked`). The event is read only for a pane that holds a line,
    a session that may be a task's, or when `read` asks for it (the folder of the reload
    records in Lem's home)."""
    pane_file = open_lines.file_of(environ)
    carries = where.may_carry(environ)
    found = raw.event() if pane_file or carries or read else {}
    if pane_file:
        open_lines.taken_off(pane_file, found, environ)
    context = recorded(found, environ) if carries else ""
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


def recorded(found: raw.Event, environ: Mapping[str, str]) -> str:
    """Put the session of the event `found` on record in its task's folder, and give the task's
    context after a compaction unless this is a review round; nothing for an input that is no
    SessionStart event, or when the folder does not take the line. Only a session that may be a
    task's (`where.may_carry`) comes here: a session that is no task's and whose pane holds no
    line of an open reads no event, and does not pay for `json`."""
    try:
        folder = task_of(found, environ)
    except OSError, ValueError:
        return ""
    frame = framed(found, folder, environ) if folder else None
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


def framed(found: raw.Event, folder: str, environ: Mapping[str, str]) -> bytes | None:
    """The framed line of the session the event names, for the task of `folder`, in the
    agterm session of `environ`; None when the event names no Claude Code session, no
    transcript, or a source of no known name."""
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
    kept = {**line, "pane": pane}
    seat = environ.get("LEM_SEAT", "").strip()
    if seat:
        kept["seat"] = seat
    return frame(json.dumps(kept, ensure_ascii=False).encode())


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
