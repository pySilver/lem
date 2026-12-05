"""The owner's answers written into an ask: the first answer of each question counts, and a second
answer to a question answered before, or to one withdrawn, records nothing and says the answer
on record and where it came from (`docs/plans/2026-12-04-questions-on-plannotator.md`, "One
answer, wherever it comes from"; criterion 4). It says it once: the question keeps the Inbox
reply of that late answer as read, and no later read says it again
(`docs/plans/2026-12-04-answered-reply-clears.md`, criteria 1 and 2).

A question of an ask is named by its key `ASK/N`: the ask's id and the question's number in it.
"""

from collections.abc import Callable
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import late
from lem.records.asks import Answer, Ask, Source, State
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from lem.model.asks.picked import Pick
    from lem.records.asks import Question

ANSWERED = "answered"
OPEN = "open"

# Where answers came from, when, and the page that carried them.
type Came = tuple[Source, Moment, int | None]
# A change of one ask, and what it says of the answers.
type Step = Callable[[Ask], Applied]


class Taken(Frozen, frozen=True, kw_only=True):
    """One question as a command says it: its key `ASK/N`, its number in the ask, its prompt,
    its state, and its answer on record, which says where it came from."""

    question: str
    number: int
    prompt: str
    state: State
    answer: Answer | None = None

    def line(self) -> str:
        """The question and its answer on record, in one line."""
        words = self.answer.words if self.answer else self.state
        return f"{self.prompt} {words}"


class Applied(Frozen, frozen=True, kw_only=True):
    """An ask after the answers given to it: the ask, each answer it recorded, each answer it
    did not, since the question was answered or withdrawn before, and the Inbox replies of
    those late answers it kept as read."""

    ask: Ask
    recorded: tuple[Taken, ...] = ()
    before: tuple[Taken, ...] = ()
    marked: tuple[str, ...] = ()


def key_of(ask: Ask, question: Question) -> str:
    """The key `ASK/N` of the question."""
    return f"{ask.id}/{question.number}"


def taken(ask: Ask, question: Question) -> Taken:
    """The question as a command says it."""
    return Taken(
        question=key_of(ask, question),
        number=question.number,
        prompt=question.prompt,
        state=question.state,
        answer=question.answer,
    )


def answered_one(question: Question, pick: Pick | None, came: Came) -> Question:
    """`question` with `pick` recorded when it is open, `came` saying where it came from,
    when and on which page; else as it is."""
    if pick is None or question.state != OPEN:
        return question
    source, now, page = came
    answer = Answer(
        words=pick.words,
        picked=pick.picked,
        note=pick.note,
        source=source,
        at=now,
        page=page,
        reply=pick.reply,
        sent_at=pick.sent_at,
    )
    return replace(question, state=ANSWERED, answer=answer)


def recorded_of(was: Ask, done: Ask) -> tuple[Taken, ...]:
    """Each question of `done` that the answers changed from `was`."""
    changed = [
        after
        for before, after in zip(was.questions, done.questions, strict=True)
        if after is not before
    ]
    return tuple(taken(done, after) for after in changed)


def applied(ask: Ask, picks: tuple[Pick, ...], came: Came) -> Applied:
    """`ask` with each pick of `picks` recorded on its open question; `came` is where the
    picks came from, when, and the page that carried them. A pick of a question answered or
    withdrawn before records nothing and says the answer on record once: the Inbox reply that
    carried it is kept on that question as read (`model/asks/late.py`), so neither it nor the
    answer on record itself, which the Inbox gives at each read of the thread, is said again
    (`Pick.repeats`)."""
    by_number = {pick.number: pick for pick in picks}
    met = late.late_of(ask, picks)
    questions = (
        answered_one(one, by_number.get(one.number), came) for one in ask.questions
    )
    done = replace(ask, questions=tuple(questions))
    again = (taken(ask, one) for one in ask.questions if one.number in met)
    return Applied(
        ask=late.kept(done, met),
        recorded=recorded_of(ask, done),
        before=tuple(again),
        marked=late.replies(met),
    )
