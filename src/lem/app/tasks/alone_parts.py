"""The owner's word on one part of a feature, after its write on the feature (`alone.py`).

The parts the word reaches are read before any write. A part can come to its end before its own
write: its merge went its way, or it ended (dropped or answered). Neither refuses the word, which
changed the feature already, so no line and no message says that the word changed nothing; the
line names each such part in the sentence of its kind, as a dropped or answered part had no
merge (`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task 2 and question 7 of its
plan talk).
"""

from typing import TYPE_CHECKING

from lem.app.tasks import alone_one
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.tasks.alone_reach import Reach
    from lem.model.task import alone_word

# The refusals of a part that came to its end between the read of the parts and its write: its
# merge went its way, or it ended (`model/task/alone_word.py`, `model/decisions/book.py`).
PAST = frozenset(("merged", "merge-on-its-way", "ended"))


class Past(Frozen, frozen=True, kw_only=True):
    """A part the word did not reach, as it came to its end between the read of the parts and
    its write: its name, and whether it ended rather than its merge went its way."""

    task: str
    ended: bool


# The word on one part, or the part it did not reach.
type Reached = alone_one.Went | Past


def part_went(reach: Reach, slug: str, word: alone_word.Word) -> Reached:
    """The word on one part; the part it did not reach, when its merge went its way or it
    ended since the read of the parts."""
    try:
        return alone_one.gone(reach, slug, word)
    except Refusal as refusal:
        if refusal.code in PAST:
            return Past(task=slug, ended=refusal.code == "ended")
        raise


def named(went: tuple[Reached, ...], *, ended: bool) -> tuple[str, ...]:
    """The name of each part of `went` the word did not reach, of those that ended or of those
    whose merge went its way."""
    past = (one for one in went if isinstance(one, Past))
    return tuple(one.task for one in past if one.ended == ended)
