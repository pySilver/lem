"""An ask in the task's record: kept by its id, its receipt, the replies a session was woken for,
and the asks a later session or Lem's server must send or read.

An ask with no receipt whose place is the Inbox was written and never reached it (its session
stopped, or the Inbox stopped between the write and the send); the next `lem ask show` sends it
as the session that runs it, with its stored idempotency key (decision 2 of the plan's ladder),
and the server sends it while the task has no live session, and a moved ask also while its
session lives (`addons/inbox/moves.py`). A line or the criteria of a
talk wait in the session and have no receipt by design: nothing ever sends them; a talk's page is
an ask of the Inbox (`Ask.at_mac`). A receipt of a send the Inbox
returned from before (`replayed`) leaves one already on record as it is: that one names the
sender of the message. The first receipt keeps on the ask whether its wait counts past the
owner's yes (`after_yes.py`), and the receipt of a moved ask moves the questions it carries in the
same write (`moved_receipt.py`).

A moved ask withdrawn before the Inbox took it is sent again with its key, as long as its
withdrawal waits for a receipt (`moved.held_back`): a send whose receipt was lost reached the
Inbox all the same, and only the receipt that send again gets puts the withdrawal due, so no
question of it stays open in the owner's Inbox.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import after_yes, held, made, moved, moved_receipt

if TYPE_CHECKING:
    from lem.records.asks import Ask, Receipt
    from lem.records.record import Record


def placed(asks: tuple[Ask, ...], ask: Ask) -> tuple[Ask, ...]:
    """`asks` with `ask` in place of the ask of its id, or added after the others."""
    ids = [one.id for one in asks]
    if ask.id not in ids:
        return (*asks, ask)
    where = ids.index(ask.id)
    after = asks[where + 1 :]
    return (*asks[:where], ask, *after)


def kept(record: Record, ask: Ask) -> Record:
    """The record with `ask` in place of the ask of its id, or added after the others."""
    task = replace(record.task, asks=placed(record.task.asks, ask))
    return replace(record, task=task)


def unsent(record: Record) -> tuple[Ask, ...]:
    """The asks of the Inbox with no receipt whose questions still wait, in their order, and
    each moved ask withdrawn before its receipt whose withdrawal waits for one
    (`moved.held_back`); any other ask withdrawn before its send is never sent, nor one that
    waits in the session."""
    return tuple(
        ask
        for ask in record.task.asks
        if (ask.place == "inbox" and ask.receipt is None and made.waiting(ask))
        or moved.held_back(ask)
    )


def read_now(record: Record) -> tuple[Ask, ...]:
    """The asks the Inbox took whose questions still wait: a reply of the owner to one of them
    is read in its thread."""
    return tuple(
        ask for ask in record.task.asks if ask.receipt is not None and made.waiting(ask)
    )


def received(
    record: Record,
    ask_id: str,
    keys: tuple[str, ...],
    receipt: Receipt,
    *,
    replayed: bool,
) -> Record:
    """The record with the Inbox's `receipt` of the ask `ask_id` and the key of each of its
    questions, whether its wait counts past the owner's yes (`after_yes.py`), the
    withdrawal decided while its send was under way put due (`held.py`), and for a moved ask
    the questions it carries moved (`moved_receipt.py`); as it is when the Inbox returned the
    message from before (`replayed`) and the ask holds a receipt already."""
    ask = next(one for one in record.task.asks if one.id == ask_id)
    if replayed and ask.receipt is not None:
        return record
    counted = after_yes.after_yes(record, ask, replayed=replayed, at=receipt.at)
    given = replace(made.received(ask, keys, receipt), after_yes=counted)
    asks = moved_receipt.settled(
        record.task, held.released(given), len(keys), receipt.at
    )
    return replace(record, task=replace(record.task, asks=asks))


def sent_by(ask: Ask, claude: str) -> bool:
    """Whether the session named `claude` (`app/sessions/identity.py`) sent the ask: never one
    the server sent, nor one a session sent with no id."""
    sender = ask.receipt.sender if ask.receipt else made.SERVER
    return sender.by == "session" and sender.claude == claude


def woke(ask: Ask, replies: tuple[str, ...]) -> Ask:
    """The ask with `replies`, the owner's replies a session was woken for, kept once each."""
    woken = dict.fromkeys((*ask.woken, *replies))
    return replace(ask, woken=tuple(woken))
