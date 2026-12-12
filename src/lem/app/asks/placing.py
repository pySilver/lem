"""The place of an ask read inside the write that records it (`model/asks/placed.py`): the changes
that `recorded.py` and `criteria_ask.py` hand to the write of the task's record, so the place
comes from the record that write changes, never from one read before it.

`lem ask put` makes its write, and what the command says of it, from the record read before the
task's lock; a write that another write came before is refused as stale, so the write is made
again from the record read then (`app/decisions/writing.py`). The criteria's page that lacks its
explainer, and an ask that names one whose file is not there, are refused in the make, before
anything is written (`model/asks/explaining.py`)."""

from functools import partial
from typing import TYPE_CHECKING

from lem.model.asks import placed

# What the write of an ask put on record (`model/asks/placed.py`).
type Placed = placed.Placed

if TYPE_CHECKING:
    from lem.app.decisions.writing import Change
    from lem.records.asks import Ask
    from lem.records.record import Record


def placing(record: Record, *, ask: Ask, found: bool) -> tuple[Change, Placed]:
    """The write of `ask` in its place, read from the record it changes, as
    `app/decisions/writing.py` takes it, and what the write put on record; `found` whether the
    file of the explainer it names is in the task's folder."""
    after, done = placed.placed(record, ask, found=found)
    return partial(made, after=after), done


def made(_record: Record, *, after: Record) -> Record:
    """`after`, the write made from the record the make read."""
    return after


def criteria_placing(record: Record, *, ask: Ask, copy: str, found: bool) -> Record:
    """The record with the criteria's ask in its place, the copy of the criteria `copy` and its
    explainer attached only to an ask of the Inbox; refused when the task runs without the owner
    and when the page lacks its explainer (`found` whether the file of the
    one it names is in the task's folder)."""
    return placed.criteria_kept(record, ask, copy, found=found)
