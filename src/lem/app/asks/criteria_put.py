"""`lem ask put SLUG --criteria`: the criteria that wait for the owner's yes, asked once as an ask
that Lem writes (`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer";
criterion 2).

Above the criteria stand his note when they are asked again after his No, the one line of the
personas' read or of its skip, the session's part (`--above FILE`: the personas' result with the
answers that flagged a criterion, which a read of this text that doubts one requires), a
change's pairs and loads, and his directions (`criteria_parts.py`). Then the task's
`criteria.md` whole, as the Inbox draws it: each line that would open a block of the Inbox
changed and every other line as it is, with their grilling after them, then one question,
"Approve the criteria of SLUG?", with Yes and No, always last; the Inbox gives every question a
box for his note. A copy of the same criteria is attached, so a note on a line comes back with
that line. It is written before its send (`criteria_ask.py`), sent as the session that runs the
command, and each effect an older criteria's ask owes runs after it.
"""

from typing import TYPE_CHECKING

from lem.app.asks import criteria_ask, criteria_parts, due, recorded, send
from lem.app.asks import inbox as inboxes
from lem.app.asks.put import Put, said
from lem.app.criteria import texts, where
from lem.kernel import clock, locks
from lem.model.asks import made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Plannotator


def put(
    folder: Path,
    slug: str,
    claude: str | None,
    plannotator: Plannotator,
    above: Path | None = None,
) -> Put:
    """Ask the owner's yes to the criteria that wait for it, with the session's part of the
    file `above` over them, and send it as the session."""
    here = where.acting_of(folder, slug)
    raw = texts.bytes_of(here.sheet, "the criteria that wait for the owner's yes")
    session = criteria_parts.checked(here, raw, above)
    inboxes.running(plannotator)
    with locks.held(here.folder / recorded.LOCK):
        ask = criteria_ask.written(here, here.read(), raw, session)
    done = send.sent(
        plannotator,
        (here.workspace.state, slug),
        ask,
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
