"""What Lem's board server does with a task's asks, at each look of the Inbox
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "Who sends" and "His reply when the session
that asked is gone").

For a task with no live session, the server runs each effect an answer owes that is still due
(`due.py`), then sends each ask that has no receipt from its stored message with its own
idempotency key, as the server (`send.py`): a send the Inbox took just before the session stopped
comes back as the first message, never as a second one, and the receipt goes into the ask. An
ask with a receipt is never sent again.

For a task with a live session, the server wakes it for the owner's replies to the asks it did
not send (`woken.py`). While the owner is away from the Mac, the server's move sends the moved ask
of such a task and runs the effects its asks owe (`addons/inbox/moves.py`).

The server decides nothing: only a session records an answer.
"""

from typing import TYPE_CHECKING

from lem.app.asks import due, send
from lem.model.asks import kept, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_messages import Effects
    from lem.records.base import Moment
    from lem.records.record import Record


def owed(port: Effects, state: Path, record: Record) -> tuple[str, ...]:
    """Run the effects the asks of `record` owe; each that failed and stays due, as
    `ASK: EFFECT: WHY`. A task that owes nothing makes no call."""
    if not any(ask.due for ask in record.task.asks):
        return ()
    return due.ran(state, record.task.slug, port)


def unsent(port: Effects, state: Path, record: Record, now: Moment) -> tuple[str, ...]:
    """For a task with no live session: run its effects due, then send each ask of `record`
    with no receipt as the server; each effect that failed and stays due. A send the Inbox
    refuses is raised, with its ask on record for the next look."""
    failed = owed(port, state, record)
    where = (state, record.task.slug)
    for ask in kept.unsent(record):
        send.sent(port, where, ask, made.SERVER, now)
    return failed
