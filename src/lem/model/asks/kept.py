"""An ask in the task's record: kept by its id, its receipt, the replies a session was woken for,
and the asks a later session or Lem's server must send or read.

An ask with no receipt whose place is the Inbox was written and never reached it (its session
stopped, or the Inbox stopped between the write and the send); the next `lem ask show` sends it
as the session that runs it, with its stored idempotency key (decision 2 of the plan's ladder),
and the server sends it while the task has no live session. An ask of a talk waits in the
session and has no receipt by design: nothing ever sends it. A receipt of a send the Inbox
returned from before (`replayed`) leaves one already on record as it is: that one names the
sender of the message. The first receipt keeps on the ask whether its wait counts past the
owner's yes (`after_yes.py`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import after_yes, held, made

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
    """The asks of the Inbox with no receipt whose questions still wait, in their order: an
    ask withdrawn before its send is never sent, nor one of a talk, which waits in the
    session."""
    return tuple(
        ask
        for ask in record.task.asks
        if ask.place == "inbox" and ask.receipt is None and made.waiting(ask)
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
    questions, whether its wait counts past the owner's yes (`after_yes.py`), and the
    withdrawal decided while its send was under way put due (`held.py`); as it is when the
    Inbox returned the message from before (`replayed`) and the ask holds a receipt already."""
    ask = next(one for one in record.task.asks if one.id == ask_id)
    if replayed and ask.receipt is not None:
        return record
    counted = after_yes.after_yes(record, ask, replayed=replayed, at=receipt.at)
    given = replace(made.received(ask, keys, receipt), after_yes=counted)
    return kept(record, held.released(given))


def sent_by(ask: Ask, claude: str) -> bool:
    """Whether the session of the Claude Code id `claude` sent the ask: never one the server
    sent, nor one a session sent with no id."""
    sender = ask.receipt.sender if ask.receipt else made.SERVER
    return sender.by == "session" and sender.claude == claude


def woke(ask: Ask, replies: tuple[str, ...]) -> Ask:
    """The ask with `replies`, the owner's replies a session was woken for, kept once each."""
    woken = dict.fromkeys((*ask.woken, *replies))
    return replace(ask, woken=tuple(woken))
