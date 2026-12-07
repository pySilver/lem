"""The place of an ask read inside the write that records it (`model/asks/placed.py`): the changes
that `recorded.py` and `criteria_ask.py` hand to the write of the task's record, so a "go alone"
said since the session's first check decides the place of the ask, never a word read before the
write.

`lem ask put` makes its write, and what the command says of it, from the record read before the
task's lock; a write that another write came before is refused as stale, so the write is made
again from the record read then (`app/decisions/writing.py`). A refusal of the ask for its
explainer (`model/asks/explaining.py`) is raised in the write, after that check, so it stands only
for the record the write changes: a "go alone" said meanwhile makes the write again, and the ask is
taken for the owner, which no explainer needs."""

from functools import partial
from typing import TYPE_CHECKING

from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import explaining, placed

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
    try:
        after, done = placed.placed(record, ask, clock.now(), found=found)
    except Refusal as refusal:
        if refusal.code != explaining.CODE:
            raise
        return partial(refused, refusal=refusal), placed.Placed(ask=ask)
    return partial(made, after=after), done


def made(_record: Record, *, after: Record) -> Record:
    """`after`, the write made from the record the make read."""
    return after


def refused(_record: Record, *, refusal: Refusal) -> Record:
    """Raise `refusal`, the ask's refusal for its explainer, in the write, so that a write
    another came before is made again first."""
    raise refusal


def criteria_placing(record: Record, *, ask: Ask, copy: str, found: bool) -> Record:
    """The record with the criteria's ask in its place, the copy of the criteria `copy` and its
    explainer attached only to an ask of the Inbox; refused when the task goes alone now, and
    when the page lacks its explainer (`found` whether the file of the one it names is in the
    task's folder)."""
    return placed.criteria_kept(record, ask, copy, found=found)
