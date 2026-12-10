"""What the session says of a move of its talk's questions to the owner's Inbox, and what it may no
longer ask (`moved.py`; `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 4,
criteria 4 and 6).

After the receipt of a moved ask, each question it carries has one place, the Inbox: the session
says one line with the thread's link and that the owner may type his answer there too, whether
the end of the page the move stopped (`lem ask page`), a wake of the board server (`lem ask
show`) or a page asked again (`lem ask page`, refused `ask-in-inbox`) brings it. Nothing moves
back: while the moved ask waits, the talk asks nothing new (`moved-waits`), so that one talk
never waits in two places; once the owner answered each of its questions, in the Inbox or typed
in the session, the next question opens in the session as before.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.asks import made, moved

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.task import Task

# The line of criterion 4, with the thread's link.
LINE = (
    "The questions moved to your Inbox while you were away: {0}. You may type your answer "
    "here too."
)


def line_of(ask: Ask) -> str | None:
    """The line of `ask` when it is a moved ask whose receipt moved its questions and one of
    them still waits; None for any other ask."""
    if ask.receipt is None or not moved.took_effect(ask):
        return None
    return LINE.format(ask.receipt.url) if made.waiting(ask) else None


def moved_of(task: Task, ask: Ask) -> Ask | None:
    """The moved ask that took the questions of `ask` to the Inbox: `ask` itself when it is
    one, else the moved ask whose receipt took one of its questions out of the session; None
    when no move took them."""
    if moved.took_effect(ask):
        return ask
    for one in ask.questions:
        found = moved.carrier(task, f"{ask.id}/{one.number}")
        if found is not None and one.state != "open":
            return found[0]
    return None


def waits_in_inbox(task: Task) -> Ask | None:
    """The task's moved ask whose receipt moved its questions, while one of them waits for the
    owner in the Inbox; None when none waits."""
    found = moved.waiting(task)
    if found is None or not moved.took_effect(found):
        return None
    return found


def asked_anew(task: Task) -> Refusal | None:
    """Why the talk of `task` asks nothing new now: the questions a move took to the Inbox wait
    for the owner there; None when none waits."""
    found = waits_in_inbox(task)
    if found is None or found.receipt is None:
        return None
    slug, link = task.slug, found.receipt.url
    return Refusal(
        "moved-waits",
        f"the questions of {slug} moved to the owner's Inbox while he was away from the Mac "
        f"({link}) and wait for his answer: the talk asks nothing new while they "
        "wait, so that it waits in one place",
        f"wait for his answers, in the Inbox or typed in the session (lem ask show {slug} "
        "lists the questions that wait); then put this question again, which opens in the "
        "session",
    )
