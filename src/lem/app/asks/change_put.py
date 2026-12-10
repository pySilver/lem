"""`lem decisions criterion SLUG ... --decision HELP`, HELP the owner's help on a breaker: the
change and Lem's ask of his one Yes or No on it, written in one write (`change_ask.py`), then
sent to the task's thread in his Inbox as the session that runs the command, when that is the
ask's place; the line the session says of it (`app/asks/put.py`, `said`): in the session, the
question itself; in the Inbox, the question, the thread's link and that he may type his answer
here. The Inbox must run for an ask of the Inbox, before anything is written; an ask whose send
did not happen goes with the next `lem ask show`, as every ask of the Inbox does. An ask of the
Inbox attaches its explainer, when it is a page.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.asks import change_ask, explained, inbox, send
from lem.app.asks.put import said
from lem.kernel import clock
from lem.model.asks import made, place
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.decisions.criterion import Asked
    from lem.ports.plannotator import Plannotator
    from lem.records.decisions import Decision
    from lem.records.record import Record


class Asking(Frozen, frozen=True, kw_only=True):
    """Whether the owner typed his help in the task's session, the name of the session that
    runs the command (`app/sessions/identity.py`), which sends the ask to his Inbox, and the
    explainer page the session made for an ask that is a page."""

    typed: bool = False
    claude: str | None = None
    explainer: explained.Named = explained.NONE


@dataclass(frozen=True, kw_only=True, slots=True)
class Put:
    """The record after the write, the change, its ask's id and the session's line of it."""

    record: Record
    change: Decision
    ask: str
    say: str


def put(
    state: Path, slug: str, asked: Asked, asking: Asking, plannotator: Plannotator
) -> Put:
    """The change `asked` and its ask on record, the ask sent to the Inbox when that is its
    place, and what the command says of them."""
    if not asking.typed:
        inbox.running(plannotator)
    record = change_ask.written(
        state, slug, asked, typed=asking.typed, named=asking.explainer
    )
    ask = record.task.asks[-1]
    if ask.place == place.IN_INBOX:
        sender = made.sender_of(asking.claude)
        ask = send.sent(plannotator, (state, slug), ask, sender, clock.now())
    change = record.task.decisions[-1]
    line = said(slug, ask)
    return Put(record=record, change=change, ask=ask.id, say=line)
