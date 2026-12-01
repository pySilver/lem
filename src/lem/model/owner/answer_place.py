"""Where the owner gave an answer: in his Inbox, on the board, or in the task's session.

An answer from his Inbox is the board server's (`source` "board") with `inbox` beside it, the
form Lem 0.4.5 reads (`records/questions.py`).
"""

from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from lem.records.questions import Answer

type Place = Literal["inbox", "board", "session"]


def place(given: Answer) -> Place:
    """Where he gave `given`."""
    if given.inbox:
        return "inbox"
    return "board" if given.source == "board" else "session"
