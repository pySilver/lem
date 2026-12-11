"""The file of what Lem did to a task's sessions, `tasks/SLUG/session-acts.jsonl`: one framed line
for each act of `app/sessions/acts.py`, as `store.sessions` writes the lines of `session-start`.

A writer appends a line end, the JSON and a line end in one `os.write`, so two writers never mix
their bytes; a reader skips an empty line and a damaged one. A session is named by agterm's id,
which is matched in no regard to case: agterm prints ids in capitals, and a pane's environment
may hold them in either.

The newest open (`newest_open`) says where and in which phase the task's sessions ran; the session
that carries the task now (`carrier`) is that open too, but none when it is a here open
(`acts.HERE`) that a later close of the same session follows: the owner's own session, which
carries the task no more once its shape let it go.
"""

import contextlib
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.sessions.acts import HERE, Act, Close, Open, Wake
from lem.kernel import files, locks
from lem.model.task.table import ENDED
from lem.store import guard, tasks

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from lem.ports.terminal import Side

ACTS = "session-acts.jsonl"


def append(folder: Path, act: Act) -> None:
    """Append one framed line to the task folder's file of acts; refused in a state folder of
    the Lem before."""
    guard.writable(folder.parents[1])
    files.append_frame(folder / ACTS, msgspec.json.encode(act))


def reached(folder: Path, act: Open | Wake) -> None:
    """Order a new open or wake beside the task's end under the journal's lock."""
    state = folder.parents[1]
    guard.writable(state)
    with locks.held(folder / tasks.LOCK):
        ended = tasks.read(state, folder.name).task.status in ENDED
        append(folder, replace(act, after_end=ended))


def read(folder: Path) -> tuple[Act, ...]:
    """Every readable act of the task folder, in the order written; refused in a state folder
    of the Lem before."""
    guard.readable(folder.parents[1])
    try:
        body = (folder / ACTS).read_bytes()
    except FileNotFoundError:
        return ()
    found = []
    for raw in filter(bytes.strip, body.split(b"\n")):
        with contextlib.suppress(msgspec.DecodeError):
            found.append(msgspec.json.decode(raw, type=Act))
    return tuple(found)


def same(one: str | None, other: str | None) -> bool:
    """Whether two ids name one session of agterm."""
    if not one or not other:
        return False
    return one.upper() == other.upper()


def newest_open(acts: tuple[Act, ...]) -> Open | None:
    """The task's newest session that Lem opened."""
    opens = [act for act in acts if isinstance(act, Open)]
    return opens[-1] if opens else None


def carrier(acts: tuple[Act, ...]) -> Open | None:
    """The session that carries the task now: its newest open, but none when that is a here
    open that a later close of the same session follows."""
    newest = newest_open(acts)
    if newest is None or newest.why != HERE:
        return newest
    return None if let_go(acts, newest.session) else newest


def let_go(acts: tuple[Act, ...], session: str) -> bool:
    """Whether a close of the session `session` follows the newest open on record."""
    for act in reversed(acts):
        if isinstance(act, Open):
            return False
        if isinstance(act, Close) and same(act.session, session):
            return True
    return False


def opened_here(acts: tuple[Act, ...], session: str) -> bool:
    """Whether an open of the session `session` is a here open: the owner's own session,
    which Lem never renames and never closes."""
    return any(
        isinstance(act, Open) and act.why == HERE for act in of_session(acts, session)
    )


def side_of(acts: tuple[Act, ...], session: str) -> Side:
    """The pane of the session `session` that the task's agent runs in, as its newest open
    names it; the left pane for a session no open names."""
    opens = [act for act in of_session(acts, session) if isinstance(act, Open)]
    return opens[-1].pane if opens else "left"


def newest_in(folders: Iterable[Path]) -> Open | None:
    """The newest session Lem opened for any of the tasks of `folders`."""
    opens = (newest_open(read(folder)) for folder in folders)
    return max(filter(None, opens), key=lambda opened: opened.at, default=None)


def of_session(acts: tuple[Act, ...], session: str) -> tuple[Act, ...]:
    """The acts that name the session `session`, in their order."""
    return tuple(act for act in acts if same(act.session, session))
