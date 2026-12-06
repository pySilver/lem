"""How the owner's word is written on one task (`alone_one.py`): the check that the word still
holds when its write is made, which a sweep of "busy" gives so that a "back" said while it read his
Inbox wins (`app/owner/busy_task.py`); whether a word that leaves the record as it was wakes the
task's live session; and his replies, when the sweep read them itself, so that a read that gives
no answer leaves that one task (`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, task 1).

The check runs at the make of the write and again under the task's lock, just before the record
is written (`store/tasks.py`, `update`): a word that no longer holds there refuses the write as
stale, so the write is read and made again (`app/decisions/writing.py`), and that make, whose
check now says no, writes nothing and takes no pick. So a "back" said while the write waited for
the lock wins too (task 2, question 1 of the plan talk). What stays open is a "back" written
after that check and before the record's one local write, under the lock of the word's own file,
which the task's lock does not hold (an unmeasured gap, accepted by decision 3 of the gate).

The write also says what the word did to the stop after the plan, read from the record the try
read and the one the word's change makes of it, before the check under the lock
(`alone_word.Word.stopped`; `docs/plans/2026-12-06-later-go-alone-runs-to-a-pull-request.md`,
question 2 of the talk).
"""

from dataclasses import dataclass, replace
from functools import partial
from typing import TYPE_CHECKING

from lem.app.decisions.writing import STALE
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.app.tasks.alone_acts import Replies
    from lem.model.task import alone_word
    from lem.records.record import Record

# Whether the word still holds when its write is made.
type Holds = Callable[[], bool]
# The write of a word on the record as it is, and the picks it takes.
type Making = Callable[[Record], alone_word.Making]
# The picks of a word, and what its write did to the stop after the plan; None when it writes
# nothing.
type Taken = tuple[alone_word.Picks | None, alone_word.Stop | None]
# The change of the record that a write makes, and its picks with what it did to the stop.
type Writing = Callable[[Record], tuple[Callable[[Record], Record] | None, Taken]]


@dataclass(frozen=True, kw_only=True, slots=True)
class Way:
    """How the word is written: with `holds`, no write and no pick when the word no longer
    holds; with `wakes`, a newer word that leaves the record as it was wakes the task's live
    session too; with `replies`, his replies read already, which the word does not read again."""

    holds: Holds | None = None
    wakes: bool = False
    replies: Replies | None = None

    def writing(self, making: Making, word: alone_word.Word) -> Writing:
        """The write of `making` for the word `word`, which changes nothing when the word no
        longer holds, at the make or under the task's lock."""
        return partial(
            wrote, making=held_by(making, self.holds), word=word, holds=self.holds
        )

    def given(self, replies: Replies) -> Way:
        """The same way, with his replies read already."""
        return replace(self, replies=replies)


# The word written as a word of the owner's own: no check, no wake of a record left as it was.
PLAIN = Way()


def while_held(record: Record, *, making: Making, holds: Holds) -> alone_word.Making:
    """The write of the word while it still holds; no write and no pick otherwise."""
    if not holds():
        return None, None
    return making(record)


def wrote(
    record: Record,
    *,
    making: Making,
    word: alone_word.Word,
    holds: Holds | None = None,
) -> tuple[Callable[[Record], Record] | None, Taken]:
    """The write of `making` on the record as it is, and its picks with what it does to the
    stop after the plan, read from this record and the one it writes; None for no write. With
    `holds`, a change that checks the word again under the task's lock."""
    change, picks = making(record)
    if change is None:
        return None, (picks, None)
    stop = word.stopped(record.task, change(record).task)
    if holds is not None:
        change = partial(locked, change=change, holds=holds)
    return change, (picks, stop)


def locked(
    record: Record, *, change: Callable[[Record], Record], holds: Holds
) -> Record:
    """The `change` of the record, made under the task's lock while the word still holds; a
    refusal as stale when it no longer does, so the write is made again from the record and
    the check."""
    if not holds():
        raise Refusal(
            STALE,
            "the owner's word changed while this write waited for the task's lock",
            "read the task again, and decide on what it says now",
        )
    return change(record)


def held_by(making: Making, holds: Holds | None) -> Making:
    """The write `making`; with `holds`, no write and no pick when the word no longer holds."""
    if holds is None:
        return making
    return partial(while_held, making=making, holds=holds)
