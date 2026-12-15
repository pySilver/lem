"""Where the question of the owner's wait stands now, by the place its write kept
(`place.py`; `docs/plans/2026-12-05-one-question-one-place.md`, criterion 9): what the board says
of it comes from the record, never from a word in force now, which moves no question.

A request or an order keeps its place on the owner's hold (`OwnerHold.place`), but for a hold
whose question a moved ask the Inbox took carries (`moved.py`): that question waits in the Inbox
now, while the hold keeps its place, so that no other message of the server's goes out for it.
The interview and the criteria keep it on the ask that carries the wait (`Ask.place`): for the
criteria, the ask bound to the wait's question; for the interview, the newest ask that waits;
never a moved ask whose receipt has not moved its questions yet (`moved.py`). Only while no such
ask waits does the rule of the moment say where the question will go (`place.talk_on`). An ask of
the interview that shows a version of the mockup waits on its card in the Inbox, where the owner
answers it alone, never typed in the session (`on_card`; `mockup_end.py`).
"""

from typing import TYPE_CHECKING

from lem.model.asks import made, mockup_end, moved, place, waits
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.holds import HoldPlace
    from lem.records.task import Task

# The waits whose question the owner's hold itself keeps the place of.
ON_HOLD = frozenset(("request", "order"))


def in_session(task: Task) -> bool:
    """Whether the question of the owner's wait on `task` stands in the task's session alone,
    by the place kept on its hold or its ask; by the rule of the moment while no ask carries
    it."""
    hold = task.hold
    if not isinstance(hold, OwnerHold) or hold.on not in place.TALK:
        return False
    if hold.on in ON_HOLD:
        return hold.place == place.IN_SESSION and not moved_away(task, hold)
    ask = carrying(task, hold)
    if ask is None:
        return place.talk_on(task, hold.on)
    return ask.place == place.IN_SESSION


def on_card(task: Task) -> bool:
    """Whether the question of the owner's wait on `task` is a version of the mockup, which he
    answers only on its card in the Inbox: the ask that carries the interview's hold shows
    one."""
    hold = task.hold
    if not isinstance(hold, OwnerHold) or hold.on != "interview":
        return False
    ask = carrying(task, hold)
    return ask is not None and mockup_end.is_version(ask)


def moved_away(task: Task, hold: OwnerHold) -> bool:
    """Whether a move took the question of the request or the order hold `hold` to the Inbox,
    and the hold still holds the task."""
    took = moved.carrier(task, hold.on)
    if took is None:
        return False
    return moved.hold_carried(task, took[0], hold.on)


def held_at(task: Task) -> HoldPlace | None:
    """Where the question of the owner's hold on `task` waits (`in_session`), as `lem task
    show` prints it; None for any other hold."""
    if not isinstance(task.hold, OwnerHold):
        return None
    return place.IN_SESSION if in_session(task) else place.IN_INBOX


def carrying(task: Task, hold: OwnerHold) -> Ask | None:
    """The newest ask that waits and carries the hold of the interview or the criteria: for
    the criteria, one bound to the wait's question; for the interview, any."""
    named = waits.wait_id(task, hold) if hold.on == "criteria" else None
    found = [
        ask
        for ask in task.asks
        if made.waiting(ask)
        and (named is None or (ask.criteria and ask.criteria.question == named))
        and not unmoved(ask)
    ]
    return found[-1] if found else None


def unmoved(ask: Ask) -> bool:
    """Whether `ask` is a moved ask whose receipt has not moved its questions yet: they still
    wait in the session, in the asks it carries."""
    return bool(ask.moved_from) and not moved.took_effect(ask)
