"""The owner's late answers: an Inbox reply of his that answers a question already answered or
withdrawn (`docs/plans/2026-12-04-answered-reply-clears.md`, criteria 1 to 3).

A late answer records nothing, and the first answer stays. A take says it once: the question
keeps the reply as read (`Question.late`), one mark for each question, never for the whole reply,
since one reply can carry words for a question answered before and for one that waits. A later
read of the thread gives neither a pick nor a fault for a reply so kept.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

if TYPE_CHECKING:
    from lem.model.asks.picked import Pick
    from lem.records.asks import Ask, Question

OPEN = "open"
# The late answers of one take, by the number of the question each answers.
type Late = dict[int, Pick]


def read_before(question: Question, reply: str | None) -> bool:
    """Whether a take read the answer the Inbox reply `reply` gave `question`: its answer on
    record came from that reply, or a take read that reply for it with no answer to record, a
    late answer or a request for an explainer (`Question.late`; `explain_asked.py`)."""
    if reply is None:
        return False
    answer = question.answer
    return (answer is not None and answer.reply == reply) or reply in question.late


def late_of(ask: Ask, picks: tuple[Pick, ...]) -> Late:
    """Each pick of `picks` for a question of `ask` answered or withdrawn before that no take
    read (`Pick.repeats`), by the question's number."""
    by_number = {pick.number: pick for pick in picks}
    return {
        one.number: by_number[one.number]
        for one in ask.questions
        if one.number in by_number
        and one.state != OPEN
        and not by_number[one.number].repeats(one)
    }


def marked(question: Question, pick: Pick | None) -> Question:
    """`question` with the Inbox reply of its late answer `pick` kept as read; as it is with no
    late answer, or one that names no reply."""
    if pick is None or pick.reply is None:
        return question
    return replace(question, late=(*question.late, pick.reply))


def kept(ask: Ask, late: Late) -> Ask:
    """`ask` with the reply of each late answer of `late` kept as read on its question."""
    questions = (marked(one, late.get(one.number)) for one in ask.questions)
    return replace(ask, questions=tuple(questions))


def replies(late: Late) -> tuple[str, ...]:
    """The replies of the late answers `late` kept as read, each once."""
    read = (pick.reply for pick in late.values() if pick.reply)
    return tuple(dict.fromkeys(read))
