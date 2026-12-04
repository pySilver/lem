"""What the owner's first answers to an ask owe, written in the same write as the answers
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from"):
the withdrawal of the questions they answered in the Inbox, in one message, but for answers that
came from the Inbox, where he sent them himself; the stop of each other page of the ask that
still runs; and the owner's replies Lem handled.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import owed

if TYPE_CHECKING:
    from lem.model.asks.answering import Applied, Came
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


def owes(done: Applied, came: Came, handled: tuple[str, ...]) -> Applied:
    """`done` with what its answers owe, and the replies `handled`; as it is when it recorded
    no answer."""
    if not done.recorded:
        return done
    _, now, page = came
    owing = owed.owing(done.ask, withdrawal_of(done, came))
    ask = owed.stopped(owing, now, but=page)
    kept = tuple(dict.fromkeys((*ask.handled, *handled)))
    return replace(done, ask=replace(ask, handled=kept))


def told(source: str, lines: tuple[str, ...]) -> str:
    """The words of a withdrawal of answered questions: where the answers came from, then one
    line for each."""
    listed = "\n".join(f"- {line}" for line in lines)
    place = PLACES.get(source, source)
    return f"Taken from {place}:\n\n{listed}"
