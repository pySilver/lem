"""A moved ask the Inbox has not taken, and a move that the Inbox read otherwise than Lem
(`moved.py`; `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 2, case a of
question 1 of the plan talk).

A moved ask the Inbox has not taken is withdrawn unsent when the owner is back at the Mac, or when
no question it carries still waits in the session: its questions never left the session. Its
withdrawal is held for its receipt, and it is sent again with its key (`moved.held_back`), so that
a send whose receipt was lost, whose message reached his Inbox all the same, gets the receipt
that puts the withdrawal due, and no question of it stays open there. That receipt moves
nothing (`moved.took_effect`): the questions it carried wait in the session alone, and a later
move may carry them again.
"""

from typing import TYPE_CHECKING

from lem.model.asks import kept, moved, owed

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Task

OPEN = "open"
# The words of the withdrawal of a moved ask the Inbox has not taken, and the part of its key:
# the owner is back at the Mac, or no question it carries still waits in the session.
BACK = (
    (
        "No longer asked here: the owner is back at the Mac, and these questions wait in the "
        "session"
    ),
    "back",
)
GONE = (
    "No longer asked here: the questions were answered or closed in the session",
    "gone",
)


def unread(ask: Ask) -> bool:
    """Whether the moved ask `ask` has a receipt that bound no key to its questions: the
    Inbox read them otherwise than Lem (`made.received`). A moved ask withdrawn unsent whose
    send again got its receipt has its keys, and moved nothing for another cause."""
    keyed = any(one.key for one in ask.questions)
    return ask.receipt is not None and not keyed


def failed(task: Task, keys: tuple[str, ...]) -> Ask | None:
    """The newest moved ask whose receipt moved nothing, since the Inbox read its questions
    otherwise than Lem (`moved_receipt.py`), when it carried the questions `keys` that wait
    now: the same text would fail the same way, so no move sends it again."""
    found = [ask for ask in task.asks if ask.moved_from and ask.receipt is not None]
    if not found or not unread(found[-1]):
        return None
    return found[-1] if found[-1].moved_from == keys else None


def stale(task: Task, ask: Ask) -> bool:
    """Whether no question the moved ask `ask` carries still waits in the session."""
    holds = (key for key in ask.moved_from if "/" not in key)
    if any(moved.hold_carried(task, ask, key) for key in holds):
        return False
    asked = (moved.question_at(task, key) for key in ask.moved_from if "/" in key)
    return not any(one and one.state == OPEN for one in asked)


def withdrawn_unsent(record: Record, now: Moment, *, back: bool) -> Record:
    """The record with the task's moved ask that the Inbox has not taken withdrawn, when the
    owner is `back` at the Mac or no question it carries still waits in the session: its
    questions never left the session. Its withdrawal waits for a receipt (`moved.held_back`): its
    next send, with its key, returns the message a send whose receipt was lost put in the
    Inbox, and puts the withdrawal due. As it is otherwise."""
    ask = moved.pending(record.task)
    if ask is None or not (back or stale(record.task, ask)):
        return record
    words = BACK if back else GONE
    return kept.kept(record, owed.settled(ask, "withdrawn", words, now))
