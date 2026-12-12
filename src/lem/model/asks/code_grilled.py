"""The grilling as the code check's line reads it (criterion 9 of
`docs/plans/2026-12-09-lem-proposes-the-split.md`, and its plan talk, questions 10 and 11).

A grilling is a check of the text the page shows only while it read that text and one of its
readers did not fail. Otherwise the page's line is Lem's own, `Code check: none of this text`,
with why in a few words: no grilling ran (a lead's page of a complete request), the criteria
changed after it, or every reader failed; "Reachable as written" is then no line the session may
write, since no reader checked the text. While the grilling is a check of the text, each
obstacle it found gives a pair of its place and each criterion it touches, which the line's
pairs must be among (`verdict_needs.py`).
"""

from typing import TYPE_CHECKING

from lem.model.asks.code_check import NONE, Pair, bare
from lem.model.asks.number_words import word_of
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.grilling import Grilling

NO_GRILLING = "no code check ran"
CHANGED = "the criteria changed after it"
BOTH = 2


class Grilled(Frozen, frozen=True, kw_only=True):
    """The grilling as the line reads it: why it is no check of the text shown, None when it
    is one; and each pair of a place and a criterion that an obstacle it found touches."""

    none: str | None = None
    pairs: tuple[Pair, ...] = ()

    def touches(self, pair: Pair) -> bool:
        """Whether an obstacle of the grilling touches the criterion of `pair` at its place:
        the same place, or the place the line names with the line in the code the grilling
        names (`board/rows.py` for `board/rows.py:88`)."""
        return any(
            found.criterion == pair.criterion
            and (found.place == pair.place or found.place.startswith(f"{pair.place}:"))
            for found in self.pairs
        )

    def line(self) -> str | None:
        """Lem's own line when the grilling is no check of the text shown, or None."""
        return None if self.none is None else NONE.format(why=self.none)


def failed_of(grilling: Grilling) -> str | None:
    """Why the grilling read nothing when every reader of it failed, in a few words; None when
    one did not."""
    count = len(grilling.grills)
    if any(grill.failed is None for grill in grilling.grills):
        return None
    if not count:
        return "no reader ran"
    if count == BOTH:
        return "both readers failed"
    if count == 1:
        return "its one reader failed"
    return f"all {word_of(count)} readers failed"


def grilled_of(grilling: Grilling | None, *, current: bool) -> Grilled:
    """The grilling of the task as the line reads it; `current` when it read the text the page
    shows."""
    if grilling is None:
        return Grilled(none=NO_GRILLING)
    if not current:
        return Grilled(none=CHANGED)
    failed = failed_of(grilling)
    if failed is not None:
        return Grilled(none=failed)
    obstacles = [obstacle for grill in grilling.grills for obstacle in grill.obstacles]
    pairs = (
        Pair(place=bare(obstacle.place), criterion=number)
        for obstacle in obstacles
        for number in obstacle.criteria
    )
    return Grilled(pairs=tuple(dict.fromkeys(pairs)))
