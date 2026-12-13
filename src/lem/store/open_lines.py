"""`lines/` of the state folder: the lines of an open that wait for the owner, one file for each
pane that asks, `lines/SESSION.PANE.json`, by the agterm session's id and the pane's stable token
(`records/open_lines.py`; `docs/plans/2026-12-13-shape-question-waits-on-the-board.md`, task 1).

No task folder holds a line, so no reader of a task record meets one, and the release before,
which never lists this folder, reads every task as before. A write passes `guard.writable` first,
as every writer of the store does, so that a line that is the first write of a new state folder
gives it its marker and its ignore file. Each file is written whole. One agent asks in a pane, so
a pane's file has one writer at a time; the open, the board's duty and the session-start hook of a
new conversation in the pane (`hooks/open_lines.py`) only remove it.

A file that does not read is a warning of the read of every line (`every`), never a refusal, so
that no board look stops on it; the next write of its pane replaces it. A record whose session and
pane do not name its own file is such a file too, so that every pane that reads names a file of
`lines/` and no other (as `task_file.read` holds a task record to its folder): a session or a pane
of a record is never the part of a path that `..` or `/` would take out of the folder. A path of
a session or a pane that names no file is a fault (`path_of`), never a path outside the folder.
"""

import re
from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.kernel.errors import Fault
from lem.records.base import Frozen
from lem.records.open_lines import PaneLines
from lem.store import guard

if TYPE_CHECKING:
    from pathlib import Path

LINES = "lines"
SUFFIX = ".json"
# The files of the panes, and not the hidden file of a write that has not ended.
WRITTEN = f"[!.]*{SUFFIX}"
# An agterm id or a pane's token, as a part of a file's name.
TOKEN = re.compile(r"[A-Za-z0-9-]+")


class Read(Frozen, frozen=True, kw_only=True):
    """Every pane's lines that read, and a warning for each file that does not."""

    panes: tuple[PaneLines, ...] = ()
    unread: tuple[str, ...] = ()


def keyed(session: str, pane: str) -> bool:
    """Whether `session` and `pane` can name a pane's file."""
    return bool(TOKEN.fullmatch(session) and TOKEN.fullmatch(pane))


def name_of(session: str, pane: str) -> str:
    """The name of the file of the pane `pane` of the session `session`."""
    return f"{session}.{pane}{SUFFIX}"


def path_of(state: Path, session: str, pane: str) -> Path:
    """The file of the pane `pane` of the session `session`; a fault when the two name no
    file (`keyed`), as a session with `..` or `/` would name a path outside `lines/`."""
    folder = state / LINES
    if not keyed(session, pane):
        raise Fault(
            f"Lem names no file of {folder} for the session {session!r} and the "
            f"pane {pane!r}: each is letters, digits and hyphens only."
        )
    return folder / name_of(session, pane)


def owns(path: Path, lines: PaneLines) -> bool:
    """Whether the session and the pane of `lines` name the file `path` itself."""
    return keyed(lines.session, lines.pane) and path.name == name_of(
        lines.session, lines.pane
    )


def decoded(path: Path) -> PaneLines | str:
    """The pane's lines in `path`, or the warning that says why the file does not read: one
    that does not decode, or whose session and pane do not name the file itself."""
    try:
        found = msgspec.json.decode(path.read_bytes(), type=PaneLines)
    except OSError as error:
        return (
            f"Lem omitted {path}: the line of an open does not read: {error.strerror}."
        )
    except msgspec.DecodeError as error:
        return f"Lem omitted {path}: it is no line of an open: {error}."
    if owns(path, found):
        return found
    return (
        f"Lem omitted {path}: its line of an open names the session {found.session!r} "
        f"and the pane {found.pane!r}, which name no such file."
    )


def read(state: Path, session: str, pane: str) -> PaneLines | None:
    """The lines of the pane, None when it has no file or the file does not read."""
    guard.readable(state)
    path = path_of(state, session, pane)
    if not path.is_file():
        return None
    found = decoded(path)
    return found if isinstance(found, PaneLines) else None


def every(state: Path) -> Read:
    """The lines of every pane of the workspace, by file name, and a warning for each file
    that does not read."""
    guard.readable(state)
    folder = state / LINES
    if not folder.is_dir():
        return Read()
    found = [decoded(path) for path in sorted(folder.glob(WRITTEN))]
    return Read(
        panes=tuple(each for each in found if isinstance(each, PaneLines)),
        unread=tuple(each for each in found if isinstance(each, str)),
    )


def write(state: Path, lines: PaneLines) -> None:
    """Write the pane's lines whole; a pane with no line left has its file removed."""
    if not lines.lines:
        remove(state, lines.session, lines.pane)
        return
    guard.writable(state)
    path = path_of(state, lines.session, lines.pane)
    path.parent.mkdir(exist_ok=True)
    files.write_whole(path, msgspec.json.encode(lines))


def remove(state: Path, session: str, pane: str) -> bool:
    """Remove the file of the pane; whether there was one."""
    guard.readable(state)
    path = path_of(state, session, pane)
    try:
        path.unlink()
    except FileNotFoundError:
        return False
    return True
