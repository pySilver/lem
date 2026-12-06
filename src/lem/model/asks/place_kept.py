"""Where the question of the owner's wait stands now, by the place its write kept
(`place.py`; `docs/plans/2026-12-05-one-question-one-place.md`, criterion 9): what the board says
of it comes from the record, never from the owner's word in force now, which moves no question.

A request or an order keeps its place on the owner's hold (`OwnerHold.place`). The interview and
the criteria keep it on the ask that carries the wait (`Ask.place`): for the criteria, the ask
bound to the wait's question; for the interview, the newest ask that waits. Only while no such
ask waits does the rule of the moment say where the question will go (`place.talk_on`).
"""

from typing import TYPE_CHECKING

from lem.model.asks import made, place, waits
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.busy import Busy
    from lem.records.holds import HoldPlace
    from lem.records.task import Task

# The waits whose question the owner's hold itself keeps the place of.
ON_HOLD = frozenset(("request", "order"))


def in_session(task: Task, busy: Busy | None) -> bool:
    """Whether the question of the owner's wait on `task` stands in the task's session alone,
    by the place kept on its hold or its ask; by the rule of the moment, with the owner's word
    `busy` on the machine, while no ask carries it."""
    hold = task.hold
    if not isinstance(hold, OwnerHold) or hold.on not in place.TALK:
        return False
    if hold.on in ON_HOLD:
        return hold.place == place.IN_SESSION
    ask = carrying(task, hold)
    if ask is None:
        return place.talk_on(task, hold.on, busy)
    return ask.place == place.IN_SESSION


def held_at(task: Task, busy: Busy | None) -> HoldPlace | None:
    """Where the question of the owner's hold on `task` waits (`in_session`), as `lem task
    show` prints it; None for any other hold."""
    if not isinstance(task.hold, OwnerHold):
        return None
    return place.IN_SESSION if in_session(task, busy) else place.IN_INBOX


def carrying(task: Task, hold: OwnerHold) -> Ask | None:
    """The newest ask that waits and carries the hold of the interview or the criteria: for
    the criteria, one bound to the wait's question; for the interview, any."""
    named = waits.wait_id(task, hold) if hold.on == "criteria" else None
    found = [
        ask
        for ask in task.asks
        if made.waiting(ask)
        and (named is None or (ask.criteria and ask.criteria.question == named))
    ]
    return found[-1] if found else None
