"""The line of a reload that did not take, from Lem's app: the second writer beside the plugin's
module (the plan live-sessions-take-a-new-release-without-a-stop, task 4, decision 25).

Lem's hooks module (`hooks/mod/reloader.ts`) runs `/reload-plugins` once for each newer release in
a live Claude Code session, and writes the try first into Lem's home, `reloads/SESSION.json`: the
target, the time (`at`, in milliseconds), `status` `pending`, and the one `line` the person sees
when the reload does not take. The module the reload loads marks the try `checked_in` or
`did_not_take`, and the old module, when it is still there after its wait, marks it
`did_not_take`, each with that line. A reload can load a copy of the plugin with no module (a
release before the module, or another copy than the target): its hooks run, but nothing checks
in, and the old module's wait goes with the old module. So the session's hooks read the try here,
and give the record's own line once, as a `systemMessage`, when it is still `pending`:

- at the `session-start` of the plugin a reload loaded, at once when that plugin
  (`CLAUDE_PLUGIN_ROOT`'s manifest) is not the target, since that start is itself the sign that
  another copy loaded;
- at a later hook (`corrections`, on the owner's next message), once the try is `WAIT_MS` old,
  whatever the plugin: by then any module that loaded has checked in, and an old module that
  stayed has said the line itself.

A `lem` of the session asks here which plugin the session runs now (`plugin_now`), for the older
app's line and its hold (`cli/older_app.py`, `app/tasks/wait_app.py`). `LEM_PLUGIN_ROOT`, which
the `session-start` hook wrote at the session's start, stays the start's folder after a reload in
the session's shell: a reload fires no SessionStart hook, and that export wins over the module's
`$.env.set` (Claude Code 2.1.346, 2026-12-13, task 4's live reload). For an install of `lem@lem`,
whose folder names its release, that is the older release. So each module writes its own folder
into the session's record as `root`: the one that tries, the one that checks in, and every other
one at its load, also after a `/reload-plugins` the person typed (a record of the status `loaded`
where the session had none). The record, by the id Claude Code gives the Bash tool
(`CLAUDE_CODE_SESSION_ID`), names the folder of a newer release than the start's when a reload
loaded one. The same folder tells `lem` whether the session's hooks still have their files
(`cli/plugin_gone.py`).

The text is the module's, from the record: the app writes no copy of it. A hook reads it, so it is
written with the standard library only. A file that does not read, of another form, or whose
line is no line of Lem's, says nothing. No read or write of a try raises out of this module (it
catches the failures `main.FAILURES` names): a record that holds anything odd (a nesting too deep
to read, an `at` too large for the clock, a text that does not encode) says nothing, and a write
that fails leaves no file beside the record, so that a hook's own work never stops on a try.
"""

import os
import time

from lem.hooks import fence, marker, raw, versions
from lem.hooks.main import FAILURES

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

FOLDER = "reloads"
PENDING = "pending"
DID_NOT_TAKE = "did_not_take"
# How old a pending try is before a later hook says its line: twice the module's own wait
# (`CHECK_IN_MS` of reloader.ts, 30 s), so that an old module still there says it first.
WAIT_MS = 60_000
# The letters of a session id that may name a file.
SESSION_LETTERS = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-"
)
# The longest line the module writes, with room.
LINE_MOST = 300


def folder_of(environ: Mapping[str, str]) -> str | None:
    """The folder of the reload records in Lem's home, a try's or a load's, when it is there;
    None otherwise, in Codex, which has no module, and when the folder cannot be looked at."""
    try:
        return tries_of(environ)
    except FAILURES:
        return None


def tries_of(environ: Mapping[str, str]) -> str | None:
    """The folder of the reload records in Lem's home, a try's or a load's, when it is there;
    None otherwise, and in Codex."""
    if environ.get("LEM_AGENT") == "codex":
        return None
    home = marker.home_of(environ)
    if home is None:
        return None
    folder = f"{home}/{FOLDER}"
    return folder if raw.is_folder(folder) else None


def plugin_now(environ: Mapping[str, str]) -> str:
    """The folder of the plugin the session of `environ` runs now: the one a reload of it
    loaded (`root` of its try) when its release is newer than that of `LEM_PLUGIN_ROOT`, else
    `LEM_PLUGIN_ROOT`; empty when the session named no plugin."""
    started = environ.get("LEM_PLUGIN_ROOT", "")
    if not started:
        return ""
    try:
        reloaded = root_of(environ)
    except FAILURES:
        return started
    if reloaded is None:
        return started
    now = versions.numbers(versions.version_of(reloaded))
    if now is None:
        return started
    then = versions.numbers(versions.version_of(started))
    return reloaded if then is None or now > then else started


def root_of(environ: Mapping[str, str]) -> str | None:
    """The plugin folder that the record of the session of `environ` names as `root`; None
    where Lem's home holds no record of that session, or it names no absolute folder."""
    folder = tries_of(environ)
    session = environ.get("CLAUDE_CODE_SESSION_ID", "")
    if folder is None or not session or not set(session) <= SESSION_LETTERS:
        return None
    record = read(f"{folder}/{session}.json")
    root = None if record is None else record.get("root")
    return root if isinstance(root, str) and root.startswith("/") else None


def line_of(
    found: raw.Event, environ: Mapping[str, str], *, at_start: bool
) -> str | None:
    """The line of the try of the session of the event `found` when its reload did not take,
    marked so in the record first, so that it is said once; None for any other session,
    record or time, where Lem's home holds no try, and for a try that fails to read or to be
    marked in any way."""
    try:
        return untaken(found, environ, at_start=at_start)
    except FAILURES:
        return None


def untaken(
    found: raw.Event, environ: Mapping[str, str], *, at_start: bool
) -> str | None:
    """The work of `line_of`, which may raise on an odd record."""
    folder = tries_of(environ)
    session = raw.text(found, "session_id")
    if folder is None or not session or not set(session) <= SESSION_LETTERS:
        return None
    path = f"{folder}/{session}.json"
    record = read(path)
    if record is None:
        return None
    line = due(record, environ, at_start=at_start)
    if line is None or not marked(path, record):
        return None
    return line


def message(found: raw.Event, environ: Mapping[str, str]) -> str:
    """What a later hook prints: the line of a reload that did not take as a `systemMessage`,
    or nothing."""
    line = line_of(found, environ, at_start=False)
    if line is None:
        return ""
    import json

    return f"{json.dumps({'systemMessage': line}, ensure_ascii=False)}\n"


def read(path: str) -> dict[str, object] | None:
    """The record in the file `path`; None when it does not read (a nesting too deep for the
    reader is a RecursionError) or is no object."""
    import json

    try:
        record = json.loads(raw.read_bytes(path))
    except OSError, ValueError, RecursionError:
        return None
    return record if isinstance(record, dict) else None


def due(
    record: dict[str, object], environ: Mapping[str, str], *, at_start: bool
) -> str | None:
    """The record's line when its try is pending and due now; None otherwise. An `at` too
    large for a float raises OverflowError, which `line_of` catches."""
    line = record.get("line")
    target = record.get("target")
    at = record.get("at")
    if (
        record.get("status") != PENDING
        or not isinstance(line, str)
        or not said_by_lem(line)
    ):
        return None
    if not isinstance(target, str) or not isinstance(at, int | float):
        return None
    if at_start:
        plugin = environ.get("CLAUDE_PLUGIN_ROOT", "")
        return line if plugin and versions.version_of(plugin) != target else None
    return line if time.time() * 1000 - at >= WAIT_MS else None


def said_by_lem(line: str) -> bool:
    """Whether `line` is one line of the module's form, short enough to show."""
    return line.startswith("Lem ") and "\n" not in line and len(line) <= LINE_MOST


def marked(path: str, record: dict[str, object]) -> bool:
    """Write `record`, marked `did_not_take` by the app, over the file `path` in one step,
    through a file beside it; False when the folder does not take it, when the record does not
    encode (a lone surrogate), or when the tests' fence keeps the hook out of it, and the file
    beside it is gone then. `pathlib` is imported here, by the one hook in a session that marks
    a try."""
    import json
    from pathlib import Path

    if not fence.inside(path):
        return False
    beside = Path(f"{path}.{os.getpid()}.tmp")
    closed = {**record, "status": DID_NOT_TAKE, "by": "app"}
    try:
        beside.write_text(json.dumps(closed, ensure_ascii=False), encoding="utf-8")
    except FAILURES:
        beside.unlink(missing_ok=True)
        return False
    return swapped(beside, Path(path))


def swapped(beside: Path, path: Path) -> bool:
    """Put the file `beside` in the place of `path`; False when the folder does not take it."""
    try:
        beside.replace(path)
    except OSError:
        beside.unlink(missing_ok=True)
        return False
    return True
