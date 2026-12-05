"""The place of an ask read inside the write that records it, with the owner's word on the
machine read then (`model/asks/placed.py`): the changes that `recorded.py` and `criteria_ask.py`
hand to the write of the task's record, so a "go alone" or a "busy" said since the session's
first check decides the place of the ask, never a word read before the write."""

from typing import TYPE_CHECKING

from lem.app.tasks import alone_read
from lem.kernel import clock
from lem.model.asks import placed

# What the write of an ask put on record (`model/asks/placed.py`).
type Placed = placed.Placed

if TYPE_CHECKING:
    from lem.app.decisions.writing import Change
    from lem.records.asks import Ask
    from lem.records.record import Record


def placing(record: Record, *, ask: Ask) -> tuple[Change, Placed]:
    """The write of `ask` in its place, read from the record it changes, as
    `app/decisions/writing.py` takes it, and what the write put on record."""
    busy = alone_read.word()
    after, done = placed.placed(record, ask, busy, clock.now())
    return (lambda _same: after), done


def criteria_placing(record: Record, *, ask: Ask, copy: str) -> Record:
    """The record with the criteria's ask in its place, the copy of the criteria `copy`
    attached only to an ask of the Inbox; refused when the task goes alone now and its criteria
    wait for no yes of the owner's."""
    return placed.criteria_kept(record, ask, alone_read.word(), copy)
