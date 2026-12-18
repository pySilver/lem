"""The task of a here session, read by a hook with the standard library alone.

`lem session open SLUG --why here` takes the owner's own session for a task's shape: it writes
the empty file `here/AGTERM_SESSION_ID` in Lem's home, then the open act (`acts.HERE`, with the
pane of agterm the shape runs in) in the task's `session-acts.jsonl`, and the close that lets
the session go removes the file (`app/sessions/closing.py`). The session has no `LEM_TASK`, so a
hook finds its task here: only in a session whose agterm id names such a file (`marked`), and
then from the acts files of the checkout's state alone (`slug_in`). The file decides nothing: the
task is the one whose carrier, by the rule of `log.carrier`, is a here open of this agterm
session and of this pane, and whose record has not ended. The pane matches by the stable token
agterm gives it (`AGTERM_PANE_ID`) when the open names one (`pane_id`) and the hook has it, as
`seen.side_of` follows the shape's terminal; else by the side (`AGTERM_PANE`; an open with no
pane names the left one). So a thread started in a new pane on the shape's side, after agterm
moved the shape's terminal, finds no task, and its start hook puts no line on the task's record
(`docs/plans/2026-12-17-codex-here-interview.md`, task 2). A file left behind costs a read of the
acts files and finds no task. A Claude Code chat in the other pane of the same session finds none
either, and a fresh chat in the same pane after the first one ended finds the task, since agterm
gives it the same session and pane.
"""

import os

from lem.hooks import marker, raw, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping
    from datetime import datetime
    from types import UnionType

# A line of the acts file, as JSON reads it.
type Act = dict[str, object]

# The keys of an act that a carrier's read takes.
KIND = "kind"
AT = "at"
NAMED = "session"
WHY = "why"
SIDE = "pane"
PANE_KEY = "pane_id"

# The variables of agterm that name the session and the pane a hook runs in.
SESSION = "AGTERM_SESSION_ID"
PANE = "AGTERM_PANE"
PANE_ID = "AGTERM_PANE_ID"
# The folder of the files of here sessions in Lem's home (`closing.HERE_FILES`), the file of what
# Lem did to a task's sessions (`log.ACTS`), and the `why` of a here open (`acts.HERE`).
FILES = "here"
ACTS = "session-acts.jsonl"
HERE = "here"
# The panes a task's agent runs in (`ports.terminal.Side`), and the one an open names by default.
PANES = ("left", "right")
LEFT = "left"
# The texts an open names (`acts.Open`), and the reasons of a close (`acts.CloseWhy`). Tuples, not
# sets: a damaged line may hold a value that has no hash.
OPEN_TEXTS = ("session", "name", "phase", "why")
# The keys of an open that name a text or nothing: its agterm workspace and its pane's token.
OPEN_NAMES = ("workspace", PANE_KEY)
CLOSE_WHYS = ("handoff", "ended", "owner")
# The statuses of a task that ended (`model.task.table.ENDED`).
ENDED = ("landed", "dropped", "answered")
# The letters of an agterm id, as the here open takes it for the name of its file.
ID_LETTERS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-"
)


class Pane:
    """The pane a hook runs in: its side (`AGTERM_PANE`) and its stable token
    (`AGTERM_PANE_ID`, empty when agterm gave none)."""

    __slots__ = ("side", "token")

    def __init__(self, environ: Mapping[str, str]) -> None:
        self.side = environ.get(PANE, "").strip()
        self.token = environ.get(PANE_ID, "").strip()

    def holds(self, opened: Act) -> bool:
        """Whether this is the pane the open names: by the open's token when it names one and
        this pane has a token, else by the side."""
        named = opened.get(PANE_KEY)
        if isinstance(named, str) and named and self.token:
            return named == self.token
        return opened.get(SIDE, LEFT) == self.side


def session_of(environ: Mapping[str, str]) -> str | None:
    """The agterm id of the session the hook runs in, when it can name a file."""
    session = environ.get(SESSION, "").strip()
    return session if session and set(session) <= ID_LETTERS else None


def marked(environ: Mapping[str, str]) -> bool:
    """Whether Lem's home holds the file of a here shape for this agterm session; never in a
    home of the Lem before."""
    session = session_of(environ)
    home = marker.home_of(environ)
    if session is None or home is None or not marker.has(home):
        return False
    return os.access(f"{home}/{FILES}/{session}", os.F_OK)


def slug_in(checkout: str, environ: Mapping[str, str]) -> str | None:
    """The task of the checkout's state whose here shape runs in this agterm session and pane;
    the newest such open when two would, which no open of Lem writes; None for none."""
    session = session_of(environ)
    pane = Pane(environ)
    if session is None or pane.side not in PANES:
        return None
    held = list(shapes(f"{checkout}/{where.STATE}/tasks", session, pane))
    return max(held)[1] if held else None


def shapes(tasks: str, session: str, pane: Pane) -> Iterator[tuple[datetime, str]]:
    """The moment and the name of each task of the folder `tasks` whose here shape runs in
    `session` and `pane`."""
    for name in names_in(tasks):
        at = shaped(f"{tasks}/{name}", session, pane)
        if at is not None:
            yield at, name


def names_in(tasks: str) -> list[str]:
    """The names of the task folders in `tasks`, a link left out."""
    try:
        with os.scandir(tasks) as entries:
            return [entry.name for entry in entries if is_task(entry)]
    except OSError:
        return []


def is_task(entry: os.DirEntry[str]) -> bool:
    """Whether a folder's entry is the folder of a task: no link, and a task's name."""
    return entry.is_dir(follow_symlinks=False) and set(entry.name) <= where.SLUG_LETTERS


def shaped(folder: str, session: str, pane: Pane) -> datetime | None:
    """The moment of the here open of `session` in `pane` that carries the task of `folder`;
    None when the carrier is another open or none, and when the task ended."""
    try:
        body = raw.read_bytes(f"{folder}/{ACTS}")
    except OSError:
        return None
    opened = carrier(body)
    if opened is None or not names(opened, session, pane) or ended(folder):
        return None
    return moment(opened.get(AT))


def carrier(body: bytes) -> Act | None:
    """The open that carries the task, by the rule of `log.carrier`, from the bytes of its acts
    file: the newest open, but none when it is a here open that a later close of the same
    session follows."""
    newest: Act | None = None
    closed: set[str] = set()
    for act in filter(None, map(act_of, body.split(b"\n"))):
        if act.get(KIND) == "open":
            newest, closed = act, set()
        else:
            closed.add(str(act.get(NAMED)).upper())
    if newest is None or newest.get(WHY) != HERE:
        return newest
    return None if str(newest.get(NAMED)).upper() in closed else newest


def act_of(line: bytes) -> Act | None:
    """The open or the close of a line of the acts file; None for an empty or damaged line, as
    `log.read` skips one, and for an act of another kind, which the carrier's rule passes by."""
    import json

    if not line.strip():
        return None
    try:
        act = json.loads(line)
    except ValueError:
        return None
    if not isinstance(act, dict):
        return None
    timed = moment(act.get(AT)) is not None
    return act if timed and well_formed(act) else None


def well_formed(act: Act) -> bool:
    """Whether a line is an open or a close of the form `acts.Open` and `acts.Close` decode."""
    kind = act.get(KIND)
    if kind == "close":
        return written(act, (NAMED,)) and act.get(WHY) in CLOSE_WHYS
    if kind != "open":
        return False
    texts = written(act, OPEN_TEXTS)
    named = written(act, OPEN_NAMES, str | None)
    flag = isinstance(act.get("after_end", False), bool)
    return texts and named and flag and act.get(SIDE, LEFT) in PANES


def written(
    act: Act,
    keys: tuple[str, ...],
    kind: type[str] | UnionType = str,
) -> bool:
    """Whether the act names a value of `kind` under each of `keys`: a text, by default."""
    return all(isinstance(act.get(key), kind) for key in keys)


def names(opened: Act, session: str, pane: Pane) -> bool:
    """Whether the open is a here open of the agterm session `session` in the pane `pane`,
    the session matched in no regard to case; the pane by its token when the open and the hook
    both have one, else by its side."""
    same = str(opened.get(NAMED)).upper() == session.upper()
    return opened.get(WHY) == HERE and same and pane.holds(opened)


def ended(folder: str) -> bool:
    """Whether the record of the task of `folder` says it ended; a record that does not read
    is no end."""
    import json

    try:
        record = json.loads(raw.read_bytes(f"{folder}/task.json"))
    except OSError, ValueError:
        return False
    task = record.get("task") if isinstance(record, dict) else None
    return isinstance(task, dict) and task.get("status") in ENDED


def moment(text: object) -> datetime | None:
    """The moment a text names, with its zone; None for any other value."""
    from datetime import datetime

    if not isinstance(text, str):
        return None
    try:
        at = datetime.fromisoformat(text)
    except ValueError:
        return None
    return None if at.tzinfo is None else at
