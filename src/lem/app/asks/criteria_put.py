"""`lem ask put SLUG --criteria` asks once for the owner's yes. Put the question first, then the
personas' line, the marked criteria and the cards for doubts and obstacles
(`criteria_parts.py`). A note naming a criterion is a No.

In a talk use one line on the fast track or one page on the standard track. Else attach the
criteria to the Inbox ask so a note comes back with its line. Require the page's explainer and
check any approved mockup before the write (`mockup_checks.py`).

Record the place before the send (`criteria_ask.py`). Refuse before the read while moved
questions wait in the Inbox or when the task runs without the owner. The latter takes `lem
criteria approve --alone`.
"""

from typing import TYPE_CHECKING

from lem.app.asks import (
    criteria_ask,
    criteria_parts,
    due,
    mockup_checks,
    recorded,
    send,
)
from lem.app.asks import inbox as inboxes
from lem.app.asks.put import Put, said
from lem.app.criteria import texts, where
from lem.kernel import clock, locks
from lem.model.asks import made, moved_line, place
from lem.model.criteria import alone_approval
from lem.model.owner import alone

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Plannotator


def asked_of_him(here: where.Here) -> None:
    """Refuse the criteria's ask in a task that runs without the owner, and in a talk whose
    questions a move took to his Inbox while they wait there (`moved_line.asked_anew`), before
    any file is stored."""
    task = here.read().task
    refusal = alone_approval.asked_of_him(task, alone.alone(task))
    if refusal is None and place.talk(task):
        refusal = moved_line.asked_anew(task)
    if refusal is not None:
        raise refusal


def put(
    folder: Path,
    slug: str,
    claude: str | None,
    plannotator: Plannotator,
    given: criteria_ask.Given = criteria_ask.NOTHING,
) -> Put:
    """Ask the owner's yes to the criteria that wait for it, with the session's cards of
    `given` after them, its explainer and the version of the mockup he approved, in its one
    place: sent as the session when that is the Inbox, which must run then."""
    here = where.acting_of(folder, slug)
    asked_of_him(here)
    if given.mockup is not None:
        mockup_checks.checked(here.folder, slug, given.mockup)
    raw = texts.bytes_of(here.sheet, "the criteria that wait for the owner's yes")
    checked_cards = criteria_parts.checked(here, raw, given.cards)
    if not place.talk(here.read().task):
        inboxes.running(plannotator)
    with locks.held(here.folder / recorded.LOCK):
        done = criteria_ask.written(here, here.read(), raw, checked_cards, given)
    if done.place == place.IN_INBOX:
        done = send.sent(
            plannotator,
            (here.workspace.state, slug),
            done,
            made.sender_of(claude),
            clock.now(),
        )
    return Put(
        ask=done.id,
        kind=done.kind,
        thread=done.receipt.url if done.receipt else "",
        path=str(here.folder / done.path),
        say=said(slug, done),
        due=due.ran(here.workspace.state, slug, plannotator),
    )
