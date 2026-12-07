"""How the owner's word is written on one task (`alone_one.py`): the write of the word on the
record as it is, and what the word did to the stop after the plan, read from the record the try
read and the one the word's change makes of it (`alone_word.Word.stopped`;
`docs/plans/2026-12-06-later-go-alone-runs-to-a-pull-request.md`, question 2 of the talk).
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.task import alone_word
    from lem.records.record import Record

# The write of a word on the record as it is, and the picks it takes.
type Making = Callable[[Record], alone_word.Making]
# The picks of a word, and what its write did to the stop after the plan; None when it writes
# nothing.
type Taken = tuple[alone_word.Picks | None, alone_word.Stop | None]


def wrote(
    record: Record, *, making: Making, word: alone_word.Word
) -> tuple[Callable[[Record], Record] | None, Taken]:
    """The write of `making` on the record as it is, and its picks with what it does to the
    stop after the plan, read from this record and the one it writes; None for no write."""
    change, picks = making(record)
    if change is None:
        return None, (picks, None)
    return change, (picks, word.stopped(record.task, change(record).task))
