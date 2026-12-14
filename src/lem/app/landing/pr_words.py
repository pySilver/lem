"""What one review saw outside the change, in its line of the checks of the proposal's details
(`main:land.outside_words`): how many defects, the items they were filed as, how many a builder
fixed on the way (a cheap defect the notes' `## Fixed on the way` names by its number), and how
many are seen and not filed; then how many shoulds of the change it called over the bar, the
items they were filed as, and how many are seen and not filed: a should whose item left, with its
finding recorded as fixed in this change or set aside by the owner (`lem land file --fixed` and
`--seen`). A should of the change is never counted outside it."""

import re
from functools import partial
from typing import TYPE_CHECKING

from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Filed, Finding, Reviewed

type Places = dict[str, Filed]


def named_by(number: str, text: str) -> bool:
    """Whether a text names a finding by its number (`r1.3`), and not another that starts
    the same (`r1.30`, `r11.3`)."""
    return re.search(rf"(?<![\w.]){re.escape(number)}(?![\w]|\.\d)", text) is not None


def outside(review: Reviewed, *, should: bool = False) -> tuple[Finding, ...]:
    """The defects a review saw outside the change; with `should`, the shoulds of the change
    it called over the bar instead. `file` places both."""
    return tuple(
        found
        for found in review.findings
        if found.id in review.to_file and (found.level == "should") == should
    )


def mended(fixed: str, places: Places, found: Finding) -> bool:
    """Whether a builder fixed a cheap defect on the way: filed so, or named by its number
    under the notes' `## Fixed on the way`."""
    place = places.get(found.id)
    if place is not None and place.disposition == "cheap-fixed":
        return True
    return found.against == "cheap" and named_by(found.id, fixed)


def path_of(places: Places, found: Finding) -> str | None:
    """The item a defect was filed as, or None."""
    place = places.get(found.id)
    return place.path if place else None


class Tally(Frozen, frozen=True, kw_only=True):
    """What one review saw outside the change: the defects, the items they were filed as,
    and how many were fixed on the way; and its shoulds over the bar with their items."""

    count: int
    paths: tuple[str, ...]
    fixes: int
    over: int = 0
    over_paths: tuple[str, ...] = ()

    def said(self) -> str:
        """The words of the review's line; nothing for a review that saw none."""
        return self.seen() + self.shoulds()

    def shoulds(self) -> str:
        """The words of the shoulds over the bar; nothing for none."""
        if not self.over:
            return ""
        noun = "should" if self.over == 1 else "shoulds"
        filed = filed_as(self.over_paths)
        left = self.over - len(self.over_paths)
        unfiled = f"; {left} seen, not filed" if left else ""
        return f"; {self.over} {noun} of the change over the bar{filed}{unfiled}"

    def seen(self) -> str:
        """The words of the defects outside the change; nothing for none."""
        if not self.count:
            return ""
        left = self.count - len(self.paths) - self.fixes
        noun = "defect" if self.count == 1 else "defects"
        filed = filed_as(self.paths)
        fixed = f"; {self.fixes} fixed on the way" if self.fixes else ""
        unfiled = f"; {left} seen, not filed" if left else ""
        return f"; it saw {self.count} {noun} outside the change{filed}{fixed}{unfiled}"


def filed_as(paths: tuple[str, ...]) -> str:
    """The part of a review's words that names the items its defects were filed as."""
    listed = ", ".join(f"`{path}`" for path in paths)
    return f", filed as {listed}" if paths else ""


def words(review: Reviewed, landing: Landing, fixed: str) -> str:
    """What one review saw outside the change, and its shoulds over the bar, in the words of
    its line."""
    defects, shoulds = outside(review), outside(review, should=True)
    places = {found.finding: found for found in landing.filed}
    filed = partial(path_of, places)
    return Tally(
        count=len(defects),
        paths=tuple(filter(None, map(filed, defects))),
        fixes=sum(map(partial(mended, fixed, places), defects)),
        over=len(shoulds),
        over_paths=tuple(filter(None, map(filed, shoulds))),
    ).said()
