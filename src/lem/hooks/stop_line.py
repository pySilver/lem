"""Whether the session whose turn ends still owns a line that waits for the owner in its terminal,
read by the Stop hook with the standard library alone.

Two lines count. A line of an open waits in the file of the pane (`open_lines.file_of`) while
the file holds a line and names the hook's conversation. A task's line is an open question of an
ask of kind `line` placed in the session, or an owner's hold of a request or an order placed
there that no moved ask with a receipt carries (`model/asks/moved.py`): a move's receipt
withdraws the asks it carries. It counts in the session's task (`where.task_folder`) when the
open that carries the task (`here.carrier`) is of this agterm session and pane, and the newest
line of `sessions.jsonl` of this agterm session names this conversation. A line answered,
withdrawn or moved to the Inbox no longer counts. A session with no line file and no task pays
file checks only, and reads no event.
"""

import json
from typing import TYPE_CHECKING, NamedTuple

from lem.hooks import here, open_lines, raw, where

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

# The parts of a task's record a line is read from (`records/asks.py`, `records/holds.py`).
type Part = dict[str, object]

# The file of a task's sessions, and the form of a line of it a reader takes
# (`records/sessions.VERSION`).
SESSIONS = "sessions.jsonl"
FORM = 1
IN_SESSION = "session"
OPEN = "open"
WITHDRAWN = "withdrawn"
# The waits whose question an owner's hold itself carries, with no ask (`moved.HOLDS`).
HOLDS = ("request", "order")


class Owner(NamedTuple):
    """The session that ends its turn: its environment, its conversation, the file of its
    pane's lines and the folder of its task, each None when it has none."""

    environ: Mapping[str, str]
    conversation: str | None
    pane_file: str | None
    task: str | None

    def waits(self) -> bool:
        """Whether a line of this session, pane and conversation waits now."""
        if self.conversation is None:
            return False
        pane = self.pane_file
        if pane is not None and pane_waits(pane, self.conversation):
            return True
        return self.task is not None and self.task_waits(self.task)

    def task_waits(self, folder: str) -> bool:
        """Whether this session carries the task of `folder` and a line of it waits."""
        session = here.session_of(self.environ)
        if session is None or not self.carried(folder, session):
            return False
        if self.conversation_in(folder, session) != self.conversation:
            return False
        return line_waits(part(read_json(f"{folder}/task.json"), "task"))

    def carried(self, folder: str, session: str) -> bool:
        """Whether the open that carries the task of `folder` is of the agterm session
        `session` and of this pane."""
        try:
            opened = here.carrier(raw.read_bytes(f"{folder}/{here.ACTS}"))
        except OSError:
            return False
        if opened is None or not same_session(opened, here.NAMED, session):
            return False
        return here.Pane(self.environ).holds(opened)

    def conversation_in(self, folder: str, session: str) -> str | None:
        """The conversation of the newest line of the task's `sessions.jsonl` in the agterm
        session `session`, named as `open_lines.conversation_of` names one."""
        try:
            body = raw.read_bytes(f"{folder}/{SESSIONS}")
        except OSError:
            return None
        lines = (
            started_in(loaded(line), session) for line in reversed(body.split(b"\n"))
        )
        return next(filter(None, lines), None)


def owner_of(environ: Mapping[str, str]) -> Owner | None:
    """The session that ends its turn, when its pane holds a line file or it may carry a task;
    the event is read only then, for its conversation."""
    pane_file = open_lines.file_of(environ)
    if pane_file is None and not where.may_carry(environ):
        return None
    found = raw.event()
    named = open_lines.conversation_of(found, environ)
    fallback = environ.get("CLAUDE_CODE_SESSION_ID", "").strip() or None
    task = where.task_folder(found, environ)
    return Owner(environ, named or fallback, pane_file, task)


def pane_waits(path: str, conversation: str) -> bool:
    """Whether the pane's file `path` names `conversation` and holds a line."""
    kept = read_json(path)
    lines = kept.get("lines")
    return kept.get("conversation") == conversation and bool(lines)


def started_in(started: Part, session: str) -> str | None:
    """The conversation a line of `sessions.jsonl` names, when it is of the form this release
    reads and of the agterm session `session`; None otherwise."""
    claude, agent = started.get("claude"), started.get("agent", "claude")
    if started.get("v") != FORM or not isinstance(claude, str):
        return None
    if not same_session(started, "pane", session):
        return None
    return claude if agent == "claude" else f"{agent}:{claude}"


def same_session(found: Part, key: str, session: str) -> bool:
    """Whether `found` names the agterm session `session` under `key`, in no regard to case."""
    return str(found.get(key)).upper() == session.upper()


def line_waits(task: Part) -> bool:
    """Whether the task waits on a line in its session: an open question of an ask of kind
    `line` placed there, or a hold of a request or an order placed there that no move took."""
    if task.get("status") in here.ENDED:
        return False
    asks = parts_of(task.get("asks"))
    if any(asked_in_session(ask) for ask in asks):
        return True
    hold = part(task, "hold")
    if hold.get("kind") != "owner" or hold.get("on") not in HOLDS:
        return False
    return hold.get("place") == IN_SESSION and not moved(hold, asks)


def asked_in_session(ask: Part) -> bool:
    """Whether `ask` is a line placed in the session with a question still open."""
    if ask.get("kind") != "line" or ask.get("place") != IN_SESSION:
        return False
    asked = parts_of(ask.get("questions"))
    return any(state_of(one) == OPEN for one in asked)


def moved(hold: Part, asks: Iterable[Part]) -> bool:
    """Whether a moved ask whose receipt moved its questions (`moved.took_effect`) carries
    `hold`, put before that ask was written (`moved.hold_carried`)."""
    since = here.moment(hold.get("since"))
    for ask in asks:
        asked = here.moment(ask.get("asked"))
        carries = hold.get("on") in listed(ask.get("moved_from"))
        before = since is not None and asked is not None and since <= asked
        if carries and before and took_effect(ask):
            return True
    return False


def took_effect(ask: Part) -> bool:
    """Whether the Inbox took the moved ask: a receipt, a key for each question, and not every
    question withdrawn with no answer."""
    asked = parts_of(ask.get("questions"))
    keyed = all(one.get("key") for one in asked)
    if ask.get("receipt") is None or not keyed:
        return False
    return not all(
        state_of(one) == WITHDRAWN and one.get("answer") is None for one in asked
    )


def parts_of(found: object) -> list[Part]:
    """The members of the list `found` that are objects; none when it is no list."""
    return [one for one in listed(found) if isinstance(one, dict)]


def state_of(question: Part) -> object:
    """The state of a question, `open` when the record leaves it out."""
    return question.get("state", OPEN)


def listed(found: object) -> list[object]:
    """`found` when it is a list, else an empty one."""
    return found if isinstance(found, list) else []


def part(found: Part, key: str) -> Part:
    """The object under `key`, or an empty one."""
    named = found.get(key)
    return named if isinstance(named, dict) else {}


def read_json(path: str) -> Part:
    """The JSON object of the file `path`; an empty one when it does not read."""
    try:
        return loaded(raw.read_bytes(path))
    except OSError:
        return {}


def loaded(body: bytes) -> Part:
    """The JSON object of `body`; an empty one for anything else."""
    try:
        found = json.loads(body)
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}
