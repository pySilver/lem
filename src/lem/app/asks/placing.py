"""The place of an ask read inside the write that records it, with the owner's word on the
machine read then (`model/asks/placed.py`): the changes that `recorded.py` and `criteria_ask.py`
hand to the write of the task's record, so a "go alone" or a "busy" said since the session's
first check decides the place of the ask, never a word read before the write.

`lem ask put` makes its write, and what the command says of it, from the word read before the
task's lock; under the lock its change reads the word again, and a word that changed since
refuses the write as stale, so the write is made again from the word read then
(`app/decisions/writing.py`). A "busy" whose sweep finds nothing to change on the task moves
no revision, so only that second read sees it. A refusal of the ask for its explainer
(`model/asks/explaining.py`) waits for that second read too: a "busy" said meanwhile makes the
write again, and the ask is taken for the owner, which no explainer needs."""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.decisions.writing import STALE
from lem.app.tasks import alone_read
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import explaining, placed

# What the write of an ask put on record (`model/asks/placed.py`).
type Placed = placed.Placed

if TYPE_CHECKING:
    from lem.app.decisions.writing import Change
    from lem.records.asks import Ask
    from lem.records.busy import Busy
    from lem.records.record import Record


def placing(record: Record, *, ask: Ask, found: bool) -> tuple[Change, Placed]:
    """The write of `ask` in its place, read from the record it changes, as
    `app/decisions/writing.py` takes it, and what the write put on record; `found` whether the
    file of the explainer it names is in the task's folder."""
    busy = alone_read.word()
    now = clock.now()
    try:
        after, done = placed.placed(record, ask, busy, now, found=found)
    except Refusal as refusal:
        if refusal.code != explaining.CODE:
            raise
        return partial(refused, refusal=refusal, busy=busy), placed.Placed(ask=ask)
    return partial(same_word, after=after, busy=busy), done


def held(busy: Busy | None) -> None:
    """Refuse as stale when the owner's word on the machine is no longer `busy` under the
    task's lock, so the write is made again from the word he said."""
    if alone_read.word() != busy:
        raise Refusal(
            STALE,
            "the owner's word on the machine changed while the ask was written",
            "run the command again",
        )


def same_word(_record: Record, *, after: Record, busy: Busy | None) -> Record:
    """`after`, the write made with the owner's word `busy`, while his word on the machine is
    still `busy` under the task's lock; refused as stale otherwise."""
    held(busy)
    return after


def refused(_record: Record, *, refusal: Refusal, busy: Busy | None) -> Record:
    """Raise `refusal`, the ask's refusal for its explainer made with the owner's word `busy`,
    while his word is still `busy` under the task's lock; refused as stale otherwise, so a
    "busy" said meanwhile takes the ask for him, which no explainer needs."""
    held(busy)
    raise refusal


def criteria_placing(record: Record, *, ask: Ask, copy: str, found: bool) -> Record:
    """The record with the criteria's ask in its place, the copy of the criteria `copy` and its
    explainer attached only to an ask of the Inbox; refused when the task goes alone now and its
    criteria wait for no yes of the owner's, and when the page lacks its explainer (`found`
    whether the file of the one it names is in the task's folder)."""
    return placed.criteria_kept(record, ask, alone_read.word(), copy, found=found)
