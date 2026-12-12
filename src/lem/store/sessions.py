"""`tasks/SLUG/sessions.jsonl`: the sessions of a task, one framed line each (the design's
part 3).

The `session-start` hook writes a line for each start of a task's session (`lem.hooks.session`),
and `lem session open SLUG --why here` one for the owner's own session, which started before the
task (`append`). Each appends a line end, the JSON and a line end in one `os.write` on a file
opened to append, so that two writers never mix their bytes and a line cut off by a crash ends at
the next writer's frame. The reader here splits at the line end alone and skips an empty line, a
damaged one, and one of another form.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.records.sessions import VERSION, SessionLine
from lem.store import guard, places

if TYPE_CHECKING:
    from pathlib import Path

SESSIONS = "sessions.jsonl"


def decoded(raw: bytes) -> SessionLine | None:
    """One line as a session, or None when it is damaged or of another form."""
    try:
        line = msgspec.json.decode(raw, type=SessionLine)
    except msgspec.DecodeError:
        return None
    return line if line.version == VERSION else None


def read(folder: Path) -> tuple[SessionLine, ...]:
    """Every readable session of the task folder, in the order written."""
    guard.readable(folder.parents[1])
    try:
        body = (folder / SESSIONS).read_bytes()
    except FileNotFoundError:
        return ()
    lines = (decoded(raw) for raw in body.split(b"\n") if raw.strip())
    return tuple(line for line in lines if line is not None)


def append(folder: Path, line: SessionLine) -> None:
    """Append the session `line` to the task folder's sessions, as one framed line; refused in a
    state folder of the Lem before."""
    guard.writable(folder.parents[1])
    files.append_frame(folder / SESSIONS, msgspec.json.encode(line))


def logged(state: Path, agent: str | None = None) -> list[SessionLine]:
    """Every session line of every task of the workspace, by the time each started; only the
    lines of the agent `agent` when one is given."""
    folder = state / "tasks"
    if not folder.is_dir():
        return []
    named = (path.name for path in folder.iterdir())
    slugs = sorted(name for name in named if places.SLUG.fullmatch(name))
    lines = [
        line
        for slug in slugs
        for line in read(folder / slug)
        if agent is None or line.agent == agent
    ]
    return sorted(lines, key=lambda line: line.at)
