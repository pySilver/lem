"""The file of what Lem did to a task's sessions, `tasks/SLUG/session-acts.jsonl`: one framed line
for each act of `app/sessions/acts.py`, framed as the lines of `sessions.jsonl` are.

A writer appends a line end, the JSON and a line end in one `os.write`, so two writers never mix
their bytes; a reader skips an empty line and a damaged one. A session is named by agterm's id,
which is matched in no regard to case: agterm prints ids in capitals, and a pane's environment
may hold them in either.

The newest open (`newest_open`) says where and in which phase the task's sessions ran; the session
that carries the task now (`carrier`) is that open too, but none when it is a here open
(`acts.HERE`) that a later close of the same session follows: the owner's own session, which
carries the task no more once its shape let it go.

A reader that reads every task's file again and again, as the board server's list of sessions
does at each run of its watch, reads them through `kept`: each file's acts are kept with the
stamp the file had before its read, and read again only when that stamp moved.
"""

import contextlib
import threading
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.sessions.acts import HERE, Act, Close, Open, Wake
from lem.kernel import files, locks
from lem.model.task.table import ENDED
from lem.store import guard, places, survey, tasks

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

ACTS = "session-acts.jsonl"

# A file's acts with the stamp the file had before they were read.
type Held = tuple[survey.Stamp, tuple[Act, ...]]
# The acts of each task of a list, in its order.
type Each = tuple[tuple[Act, ...], ...]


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
    return parsed(folder / ACTS)


def parsed(path: Path) -> tuple[Act, ...]:
    """Every readable act of the file of acts at `path`, in the order written."""
    try:
        body = path.read_bytes()
    except FileNotFoundError:
        return ()
    found = []
    for raw in filter(bytes.strip, body.split(b"\n")):
        with contextlib.suppress(msgspec.DecodeError):
            found.append(msgspec.json.decode(raw, type=Act))
    return tuple(found)


@dataclass
class Kept:
    """The acts of each file as `kept` last read them, by the file's path, and the path of
    each task's file by its state folder and slug, shared by every thread of the process."""

    held: dict[Path, Held] = field(default_factory=dict)
    files: dict[tuple[Path, str], Path] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def read(self, folder: Path) -> tuple[Act, ...]:
        """The acts of the task folder `folder`, read again when the file's stamp moved."""
        guard.readable(folder.parents[1])
        return self.stamped(folder / ACTS)

    def read_all(self, state: Path, slugs: Iterable[str]) -> Each:
        """The acts of the task of each slug of `slugs` in the state folder `state`, as `read`
        gives them, with the state folder's guard read once for them all: a list of every
        task's sessions reads every task's file at each run of the board server's watch.
        Refused for a name that is no task's, as `places.task_folder` refuses it."""
        guard.readable(state)
        return tuple(self.stamped(self.file_of(state, slug)) for slug in slugs)

    def file_of(self, state: Path, slug: str) -> Path:
        """The path of the file of acts of the task `slug` of the state folder `state`, made
        at its first need and kept; refused for a name that is no task's."""
        key = (state, slug)
        with self.lock:
            path = self.files.get(key)
        if path is None:
            path = places.task_folder(state, slug) / ACTS
            with self.lock:
                self.files[key] = path
        return path

    def stamped(self, path: Path) -> tuple[Act, ...]:
        """The acts of the file of acts at `path`, read again when its stamp moved."""
        stamp = survey.stamped(path)
        with self.lock:
            found = self.held.get(path)
        if stamp is not None and found is not None and found[0] == stamp:
            return found[1]
        acts = parsed(path)
        with self.lock:
            self.held.pop(path, None)
            if stamp is not None:
                self.held[path] = (stamp, acts)
        return acts


KEPT = Kept()


def kept(folder: Path) -> tuple[Act, ...]:
    """What `read` gives, kept while the stamp of the file (inode, size, modification time) stays:
    a writer appends, which moves its size and time. The stamp is read before the file, so a
    write between the two moves it again, and the next call reads the file."""
    return KEPT.read(folder)


def kept_all(state: Path, slugs: Iterable[str]) -> Each:
    """What `kept` gives for the task of each slug of `slugs` in the state folder `state`,
    with the state folder's guard read once for them all."""
    return KEPT.read_all(state, slugs)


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


def open_of(acts: tuple[Act, ...], session: str) -> Open | None:
    """The newest open of the session `session`, which names the pane of it the task's agent
    runs in; None for a session no open names."""
    opens = [act for act in of_session(acts, session) if isinstance(act, Open)]
    return opens[-1] if opens else None


def newest_in(folders: Iterable[Path]) -> Open | None:
    """The newest session Lem opened for any of the tasks of `folders`."""
    opens = (newest_open(read(folder)) for folder in folders)
    return max(filter(None, opens), key=lambda opened: opened.at, default=None)


def of_session(acts: tuple[Act, ...], session: str) -> tuple[Act, ...]:
    """The acts that name the session `session`, in their order."""
    return tuple(act for act in acts if same(act.session, session))
