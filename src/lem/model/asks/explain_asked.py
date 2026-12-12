"""The owner's words that ask for an explainer of a page, which are no answer (task 1 of
`docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`, criterion 5; plan talk,
question 7, by the personas).

A question page goes to him with no explainer, and he may ask for one in the page itself: under
"Other" on a choice question, in the answer's box of a choice question with no pick, or in the
text box of a question in words. Such words are read before any answer: the take records no
answer for that question, which still waits, keeps the Inbox reply that carried them as read on
it (`Question.late`), so no later read gives them again, and gives the question in its result as
one that asks for an explainer (`Took.explain`). The session then makes the page, closes the ask
and puts its open questions again with it. The ask of a change of his (`Ask.change`), which only
`lem decisions criterion` writes, is never read so: a close and a put again would withdraw the
change's ask, so his words there stay words, read as any words.

The words that count are the one list below, a guess: Lem's own words "explain" and "explainer",
and everyday ones that ask what a page means. They are compared whole, in small letters, with
their marks dropped and their spaces made one, and with a "please" before or after them; words
outside the list stay what they were: an answer, a fault of his words, or a note.
"""

import re
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import late
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.asks.answer_lines import Said
    from lem.model.asks.answering import Applied
    from lem.records.asks import Ask, Question

# His words that ask for an explainer of the page, as `plain` gives them: a guess.
WORDS = frozenset(
    (
        "explain",
        "explain this",
        "explain it",
        "explain that",
        "explain this page",
        "explain this question",
        "explainer",
        "an explainer",
        "explainer please",
        "make an explainer",
        "show an explainer",
        "show me an explainer",
        "i need an explainer",
        "i want an explainer",
        "can you explain",
        "can you explain this",
        "what does this mean",
        "what does it mean",
        "what is this",
        "i do not understand",
        "i dont understand",
        "i don't understand",
    )
)
POLITE = "please"
OPEN = "open"
# Each character that is no letter, digit, apostrophe or space.
MARKS = re.compile(r"[^\w' ]+")


class Request(Frozen, frozen=True, kw_only=True):
    """A request of the owner for an explainer of a page: the question's number in the ask, and
    the Inbox reply that carried it (None on a page of Lem's)."""

    number: int
    reply: str | None = None


def plain(words: str) -> str:
    """`words` in small letters, their marks dropped, their spaces made one, and a "please"
    before or after them taken off."""
    said = MARKS.sub(" ", words.lower().replace("’", "'"))
    found = said.split()
    if found and found[0] == POLITE:
        found = found[1:]
    if found and found[-1] == POLITE:
        found = found[:-1]
    return " ".join(found)


def asks_for(words: str | None) -> bool:
    """Whether `words` ask for an explainer of the page."""
    return words is not None and plain(words) in WORDS


def said_words(question: Question, said: Said) -> str | None:
    """His own words in an answer: under "Other", or in the answer's box, of a question in
    words or of a choice question with no pick."""
    if said.other is not None:
        return said.other
    if question.block == "question-text" or not said.picks:
        return said.text
    return None


def requested(
    question: Question, said: Said, reply: str | None = None
) -> Request | None:
    """The request for an explainer that `said`, which the Inbox reply `reply` carried, makes
    of `question`; None when its words ask for none."""
    if said.skipped or not asks_for(said_words(question, said)):
        return None
    return Request(number=question.number, reply=reply)


def fresh(question: Question, request: Request) -> bool:
    """Whether a take still gives `request`: its question waits, and no take read the reply
    that carried it (`late.read_before`)."""
    return question.state == OPEN and not late.read_before(question, request.reply)


def given(question: Question, request: Request) -> tuple[Request, ...]:
    """`request` as a take gives it: once, while it is `fresh`; none after."""
    return (request,) if fresh(question, request) else ()


def given_on(ask: Ask, requests: tuple[Request, ...]) -> tuple[Request, ...]:
    """Each of `requests` that is `fresh` on its question of `ask`, the ask the take writes:
    a page's read keeps every request, since a moved page is read against the ask it showed,
    whose questions the move closed, and the take judges each on the question it writes."""
    by_number = {one.number: one for one in ask.questions}
    return tuple(
        one
        for one in requests
        if one.number in by_number and fresh(by_number[one.number], one)
    )


def marked(question: Question, requests: tuple[Request, ...]) -> Question:
    """`question` with the reply of each of `requests` for it kept as read."""
    replies = tuple(
        one.reply
        for one in requests
        if one.number == question.number
        and one.reply
        and one.reply not in question.late
    )
    if not replies:
        return question
    return replace(question, late=(*question.late, *replies))


def read_on(ask: Ask, requests: tuple[Request, ...]) -> Ask:
    """`ask` with the reply of each request for an explainer kept as read on its question."""
    questions = tuple(marked(one, requests) for one in ask.questions)
    return replace(ask, questions=questions)


def handled(
    done: Applied, requests: tuple[Request, ...], replies: tuple[str, ...]
) -> Applied:
    """`done` with each request for an explainer kept as read on its question, and the reply
    that carried it handled when it is one of `replies`, those the take may hand."""
    if not requests:
        return done
    ask = read_on(done.ask, requests)
    asked = tuple(one.reply for one in requests if one.reply in replies)
    kept = tuple(dict.fromkeys((*ask.handled, *asked)))
    return replace(done, ask=replace(ask, handled=kept))


def step_with(
    step: Callable[[Ask], Applied],
    requests: tuple[Request, ...],
    replies: tuple[str, ...],
    ask: Ask,
) -> Applied:
    """The answers `step` records on `ask`, with each request for an explainer of `requests`
    kept as read and its reply handled when it is one of `replies` (`handled`)."""
    return handled(step(ask), requests, replies)


def keys_of(ask_id: str, requests: tuple[Request, ...]) -> tuple[str, ...]:
    """The key `ASK/N` of the question of each request for an explainer, of the ask
    `ask_id`."""
    return tuple(f"{ask_id}/{one.number}" for one in requests)
