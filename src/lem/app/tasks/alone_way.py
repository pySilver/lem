"""How the owner's word is written on one task (`alone_one.py`): the check that the word still
holds when its write is made, which a sweep of "busy" gives so that a "back" said while it read his
Inbox wins (`app/owner/busy_task.py`); whether a word that leaves the record as it was wakes the
task's live session; and his replies, when the sweep read them itself, so that a read that gives
no answer leaves that one task (`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, task 1).
"""

from dataclasses import dataclass, replace
from functools import partial
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.app.tasks.alone_acts import Replies
    from lem.model.task import alone_word
    from lem.records.record import Record

# Whether the word still holds when its write is made.
type Holds = Callable[[], bool]
# The write of a word on the record as it is, and the picks it takes.
type Making = Callable[[Record], alone_word.Making]
# The picks of a word, and whether its write changes the record.
type Taken = tuple[alone_word.Picks | None, bool]
# The change of the record that a write makes, and its picks with whether it writes.
type Writing = Callable[[Record], tuple[Callable[[Record], Record] | None, Taken]]


@dataclass(frozen=True, kw_only=True, slots=True)
class Way:
    """How the word is written: with `holds`, no write and no pick when the word no longer
    holds; with `wakes`, a newer word that leaves the record as it was wakes the task's live
    session too; with `replies`, his replies read already, which the word does not read again."""

    holds: Holds | None = None
    wakes: bool = False
    replies: Replies | None = None

    def writing(self, making: Making) -> Writing:
        """The write of `making`, which changes nothing when the word no longer holds."""
        return partial(wrote, making=held_by(making, self.holds))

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
    record: Record, *, making: Making
) -> tuple[Callable[[Record], Record] | None, Taken]:
    """The write of `making` on the record as it is, and its picks with whether it writes."""
    change, picks = making(record)
    return change, (picks, change is not None)


def held_by(making: Making, holds: Holds | None) -> Making:
    """The write `making`; with `holds`, no write and no pick when the word no longer holds."""
    if holds is None:
        return making
    return partial(while_held, making=making, holds=holds)
