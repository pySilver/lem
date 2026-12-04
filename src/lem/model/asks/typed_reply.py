"""His words taken from an Inbox reply one question at a time, with `lem ask took --typed
--reply`: the reply is handled only once no other question it carried words for still waits
(`docs/plans/2026-12-04-ask-answers-never-lost.md`, decision 4). A session that stops between two
typed takes of one reply leaves the reply unhandled, so `lem ask show` still lists it.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.model.asks import answer_owes, answering

if TYPE_CHECKING:
    from lem.model.asks.picked import Pick
    from lem.records.asks import Ask

# The reply his words came from, and the questions whose words it carried.
type Replied = tuple[str | None, tuple[int, ...]]


def others_wait(ask: Ask, number: str) -> bool:
    """Whether a question of `ask` but its question `number` still waits."""
    return any(
        one.state == answering.OPEN and str(one.number) != number
        for one in ask.questions
    )


def handled_of(ask: Ask, pick: Pick, replied: Replied) -> tuple[str, ...]:
    """The reply his words `pick` came from, once no other question of `ask` it carried words
    for still waits; none with no reply."""
    reply, carried = replied
    waits = [
        one
        for one in ask.questions
        if one.number in carried
        and one.number != pick.number
        and one.state == answering.OPEN
    ]
    return (reply,) if reply and not waits else ()


def taken(
    pick: Pick, came: answering.Came, replied: Replied, ask: Ask
) -> answering.Applied:
    """`ask` with his words `pick` recorded, with what they owe, and the reply they came from
    when it is handled."""
    done = answering.applied(ask, (pick,), came)
    return answer_owes.owes(done, came, handled_of(ask, pick, replied))


def step(pick: Pick, came: answering.Came, replied: Replied) -> answering.Step:
    """The step that records his words `pick` on an ask."""
    return partial(taken, pick, came, replied)
