"""What the owner's first answers to an ask owe, written in the same write as the answers
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from"):
the withdrawal of the questions they answered in the Inbox, in one message, but for answers that
came from the Inbox, where he sent them himself (the session's read of his words with no pick on a
version of the mockup, which the Inbox holds open, owes theirs by the version's rule,
`mockup_end.py`); the stop
of each other page of the ask that still runs, for a talk's page in the Inbox only once no
question of its ask waits (`owed.stopped`); and the owner's replies Lem handled. A take that
records no answer owes nothing, and hands only the replies whose late answers it kept as read.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import owed

if TYPE_CHECKING:
    from lem.model.asks.answering import Applied, Came, Taken
    from lem.records.ask_steps import Due

# Where an answer came from, as the withdrawal's message says it.
PLACES = MappingProxyType(
    {"page": "the page at the Mac", "inbox": "the Inbox", "typed": "the terminal"}
)


def withdrawal_of(done: Applied, came: Came) -> Due | None:
    """The withdrawal the answers `done` recorded owe, or None for answers from the Inbox."""
    source, now, _ = came
    if source == "inbox":
        return None
    numbers = tuple(one.number for one in done.recorded)
    lines = tuple(one.line() for one in done.recorded)
    words = (told(source, lines), "answered")
    return owed.withdrawal(done.ask, numbers, words, now)


def handed(done: Applied, handled: tuple[str, ...]) -> Applied:
    """`done` with the replies `handled` added to its ask's."""
    kept = tuple(dict.fromkeys((*done.ask.handled, *handled)))
    return replace(done, ask=replace(done.ask, handled=kept))


def owes(done: Applied, came: Came, handled: tuple[str, ...]) -> Applied:
    """`done` with what its answers owe, and the replies `handled`. When it recorded no
    answer it owes nothing, and of `handled` it hands only the replies whose late answers it
    kept as read (`Applied.marked`): a separate note of his in another reply stays unhandled
    (`docs/plans/2026-12-04-answered-reply-clears.md`, question 6 of the plan talk)."""
    if not done.recorded:
        return handed(done, tuple(one for one in handled if one in done.marked))
    _, now, page = came
    owing = owed.owing(done.ask, withdrawal_of(done, came))
    ask = owed.stopped(owing, now, but=page)
    return handed(replace(done, ask=ask), handled)


def came_from(taken: Taken) -> str:
    """A question and its answer on record, with where that answer came from; withdrawn, with
    no answer, for a question no longer asked."""
    answer = taken.answer
    if answer is None:
        return f"{taken.prompt} withdrawn, with no answer"
    place = PLACES.get(answer.source, answer.source)
    return f"{taken.prompt} {answer.words}, from {place}"


def met(before: tuple[Taken, ...]) -> str:
    """The answers on record that a late answer met, each with where it came from, as a
    refusal adds them; empty when it met none."""
    if not before:
        return ""
    listed = "; ".join(map(came_from, before))
    return (
        "; a later answer of the owner records nothing for these questions, which no longer "
        f"wait, and their answers on record stay: {listed}"
    )


def told(source: str, lines: tuple[str, ...]) -> str:
    """The words of a withdrawal of answered questions: where the answers came from, then one
    line for each."""
    listed = "\n".join(f"- {line}" for line in lines)
    place = PLACES.get(source, source)
    return f"Taken from {place}:\n\n{listed}"
