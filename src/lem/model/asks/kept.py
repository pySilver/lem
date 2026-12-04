"""An ask in the task's record: kept by its id, and the asks a later session must send or read.

An ask with no receipt was written and never reached the Inbox (its session stopped, or the
Inbox stopped between the write and the send); the next `lem ask show` sends it as the session
that runs it, with its stored idempotency key (decision 2 of the plan's ladder).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import made

if TYPE_CHECKING:
    from lem.records.asks import Ask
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
    """The asks with no receipt whose questions still wait, in their order: an ask withdrawn
    before its send is never sent."""
    return tuple(
        ask for ask in record.task.asks if ask.receipt is None and made.waiting(ask)
    )


def read_now(record: Record) -> tuple[Ask, ...]:
    """The asks the Inbox took whose questions still wait: a reply of the owner to one of them
    is read in its thread."""
    return tuple(
        ask for ask in record.task.asks if ask.receipt is not None and made.waiting(ask)
    )
