"""What the owner's first answers to an ask owe, written in the same write as the answers: the
withdrawal of the questions they answered in the Inbox, in one message, but for answers that
came from the Inbox, where he sent them himself; the stop of each other page of the ask that
still runs, for a talk's page in the Inbox only once no question of its ask waits
(`owed.stopped`); and the owner's replies Lem handled. A take that records no answer owes
nothing, and hands only the replies whose late answers it kept as read.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import owed

if TYPE_CHECKING:
    from lem.model.asks.answering import Applied, Came, Taken
    from lem.records.ask_steps import Due
    from lem.records.asks import Ask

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
    words = (told(source, lines, done.ask), "answered")
    return owed.withdrawal(done.ask, numbers, words, now)


def handed(done: Applied, handled: tuple[str, ...]) -> Applied:
    """`done` with the replies `handled` added to its ask's."""
    kept = tuple(dict.fromkeys((*done.ask.handled, *handled)))
    return replace(done, ask=replace(done.ask, handled=kept))


def owes(done: Applied, came: Came, handled: tuple[str, ...]) -> Applied:
    """`done` with what its answers owe, and the replies `handled`. When it recorded no answer it
    owes nothing, and of `handled` it hands only the replies whose late answers it kept as read
    (`Applied.marked`): a separate note of his in another reply stays unhandled.
    """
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


def told(source: str, lines: tuple[str, ...], ask: Ask) -> str:
    """The words of a withdrawal of answered questions: where the answers came from, one line for
    each, then what of the message `ask`, after them, still waits (`left`)."""
    listed = "\n".join(f"- {line}" for line in lines)
    place = PLACES.get(source, source)
    return f"Taken from {place}:\n\n{listed}\n\n{left(ask)}"


def left(ask: Ask) -> str:
    """Each question of `ask` that still waits in its message; once none waits, where the owner
    gives the task another instruction: its session, since a reply to a closed message may reach
    another question of the task's thread or nothing (`app/asks/replies.py`)."""
    waiting = [
        one.prompt or f"Question {one.number}"
        for one in ask.questions
        if one.state == "open"
    ]
    if waiting:
        listed = "\n".join(f"- {prompt}" for prompt in waiting)
        return f"Still waiting in this message:\n\n{listed}"
    slug = ask.thread
    return (
        "No question of this message waits now. Type another instruction for "
        f"{slug} in the session of {slug}, which agterm shows under that name; a reply "
        "to this message may not reach the task."
    )
