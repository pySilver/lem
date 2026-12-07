"""The questions of a task that goes alone, taken in one write: each that waits for the owner is
withdrawn in his Inbox with "No longer asked: WHY", and takes its recommended option as a decision
of Lem's (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 1 and task 1).

A decision names its ask and its question in its `why` ("the task goes alone: ask ID, question
N"), so a session that stopped after the write reads each pick in `lem decisions`. A question with
no recommended option (one that asks for his words) is withdrawn in the same write and waits for
the session's own guess (`guesses.py`). A question he answered in his Inbox with his own words,
which Lem could not read as an option (`model/asks/unread.py`), is his answer: it is neither
withdrawn nor picked, and stays open for the session's take of his words (`held`, which the
word's take of his replies gives). The criteria's ask is withdrawn and takes no decision:
its path is `lem criteria approve --alone`, which withdraws a criteria's ask that still waits
(`app/criteria/approve_alone.py`); under "busy" it stays, while the criteria of a request
somebody else wrote wait for his yes. The owner's Yes or No on a criterion his help on a breaker
changed (`change_ask.py`), and Lem's question after his No of what it should say
(`change_follow.py`), are never withdrawn and take no pick: the change is his own. A note of
his on the criteria's ask, which the session reads,
puts its question in `held` too, so the ask stays open with his note and takes no decision
(`docs/plans/2026-12-06-criteria-note-survives-go-alone.md`, task 1).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import answering, kept, made, owed
from lem.model.decisions import log
from lem.records.base import Frozen

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.asks import Ask, Question
    from lem.records.record import Record

# What the decision of each pick says, before its ask and its question.
WHY = "the task goes alone"
# No question his own words answer: the word leaves none open.
NONE_HELD: frozenset[str] = frozenset()
# The numbers of an ask's questions.
type Numbers = frozenset[int]


class Pick(Frozen, frozen=True, kw_only=True):
    """One question Lem took for the owner: its key `ASK/N`, its prompt, the option taken and
    the decision that keeps it; with no option and no decision for a question that waits for
    the session's guess."""

    question: str
    prompt: str
    chose: str | None = None
    decision: int | None = None


def named(ask: Ask, question: Question) -> str:
    """The `why` of the pick of `question`, which names its ask and its number."""
    return f"{WHY}: ask {ask.id}, question {question.number}"


def parted(ask: Ask, held: frozenset[str]) -> tuple[Numbers, Numbers]:
    """The numbers of the questions of `ask` that wait: those the word withdraws, and those
    whose keys `ASK/N` are in `held`, which stay open."""
    waiting = [one for one in ask.questions if one.state == answering.OPEN]
    kept = {one.number for one in waiting if answering.key_of(ask, one) in held}
    numbers = frozenset(one.number for one in waiting)
    return numbers - kept, frozenset(kept)


def withdrawn(
    ask: Ask,
    why: tuple[str, str],
    now: datetime,
    held: frozenset[str] = NONE_HELD,
) -> Ask:
    """`ask` with each question that waits withdrawn for the reason `why` (the owner's line and
    the part of the withdrawal's key), each marked as one the task's going alone withdrew; but
    each question in `held`, which stays open."""
    opened, keep = parted(ask, held)
    line = (f"No longer asked: {why[0]}", why[1])
    done = owed.settled(ask, "withdrawn", line, now, keep)
    questions = tuple(
        replace(one, went_alone=True) if one.number in opened else one
        for one in done.questions
    )
    return replace(done, questions=questions)


def picked(
    record: Record, ask: Ask, question: Question, now: datetime
) -> tuple[Record, Pick]:
    """The record with the recommended option of `question` taken as a decision of Lem's, and
    its pick; as it is, with a pick that waits for the session's guess, when it has none."""
    key = answering.key_of(ask, question)
    if question.recommended is None:
        return record, Pick(question=key, prompt=question.prompt)
    asked = log.Logged(
        what=question.prompt or f"question {question.number} of ask {ask.id}",
        chose=question.recommended,
        why=named(ask, question),
        by="lem",
    )
    record = log.logged(record, asked=asked, now=now)
    taken_as = len(record.task.decisions)
    pick = Pick(
        question=key,
        prompt=question.prompt,
        chose=question.recommended,
        decision=taken_as,
    )
    return record, pick


def taken_from(
    record: Record,
    ask: Ask,
    why: tuple[str, str],
    now: datetime,
    held: frozenset[str] = NONE_HELD,
) -> tuple[Record, tuple[Pick, ...]]:
    """The record with `ask` withdrawn and each of its waiting questions' picks, but those in
    `held`; the criteria's ask takes none."""
    waiting = tuple(
        one
        for one in ask.questions
        if one.state == answering.OPEN and answering.key_of(ask, one) not in held
    )
    record = kept.kept(record, withdrawn(ask, why, now, held))
    if ask.criteria is not None:
        return record, ()
    picks: list[Pick] = []
    for question in waiting:
        record, pick = picked(record, ask, question, now)
        picks.append(pick)
    return record, tuple(picks)


def taken(
    record: Record,
    why: tuple[str, str],
    now: datetime,
    *,
    criteria_stays: bool,
    held: frozenset[str] = NONE_HELD,
) -> tuple[Record, tuple[Pick, ...]]:
    """The record with each ask that waits withdrawn and its picks taken, but the criteria's
    ask when it stays (`criteria_stays`), the ask of a change of his, and each question in
    `held`, his words that wait for the session's take: the questions Lem took, in their
    order."""
    picks: list[Pick] = []
    for ask in record.task.asks:
        stays = ask.change is not None or (criteria_stays and ask.criteria is not None)
        if stays or not made.waiting(ask):
            continue
        record, more = taken_from(record, ask, why, now, held)
        picks.extend(more)
    return record, tuple(picks)
