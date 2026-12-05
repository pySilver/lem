"""His words taken from an Inbox reply one question at a time, with `lem ask took --typed
--reply`: the reply is handled only once no other question of the ask still holds words of it
that no take read, whether that question waits, was answered or was withdrawn
(`docs/plans/2026-12-04-ask-answers-never-lost.md`, decision 4;
`docs/plans/2026-12-04-answered-reply-clears.md`, question 1 of the plan talk). A session that
stops between two typed takes of one reply leaves the reply unhandled, so `lem ask show` still
lists it.

His words for a question answered or withdrawn before record nothing; the take keeps the reply
on that question as read, so no later read gives them again, but only when the Inbox's record
of that question holds his words from that reply (`carried`): a reply named by mistake marks
nothing and is handled by nothing.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.model.asks import answer_owes, answering, late

if TYPE_CHECKING:
    from lem.model.asks.picked import Pick
    from lem.records.asks import Ask, Question

# The reply his words came from, and the questions whose words it carried.
type Replied = tuple[str | None, tuple[int, ...]]


def read_first(ask: Ask, number: str) -> bool:
    """Whether a take of his words for the question `number` of `ask` reads the Inbox's
    record of the ask first: when the ask has another question, whatever its state, or that
    question no longer waits (decision 4 of the task)."""
    return any(
        str(one.number) != number or one.state != answering.OPEN
        for one in ask.questions
    )


def reply_of(question: Question, replied: Replied) -> str | None:
    """The reply his words for `question` came from, as the pick keeps it: the reply named,
    for a question that waits; for one answered or withdrawn before, only when the Inbox's
    record of it holds his words from that reply (`carried`), or a take read that reply for it
    before, else none, so a reply named by mistake is never kept as read."""
    reply, carried = replied
    if reply is None or question.state == answering.OPEN:
        return reply
    if question.number in carried or late.read_before(question, reply):
        return reply
    return None


def handled_of(ask: Ask, pick: Pick, replied: Replied) -> tuple[str, ...]:
    """The reply his words `pick` came from, once no other question of `ask` holds words it
    carried that no take read (`carried`); none with no reply."""
    reply, carried = replied
    holds = [
        one
        for one in ask.questions
        if one.number in carried and one.number != pick.number
    ]
    return (reply,) if reply and not holds else ()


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
