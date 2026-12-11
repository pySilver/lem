"""The code check's one line on the criteria page (criterion 9 of
`docs/plans/2026-12-09-lem-proposes-the-split.md`; the owner's ruling of 2026-12-08: "'Reachable as
written', or the one obstacle that stops a criterion, with two ways round. All else is in a closed
fold."). The session writes it into its cards file from the two readers' answers, one line of
one of two forms:

    Code check: Reachable as written
    Code check: One obstacle stops criterion 3: board/rows.py
    Code check: Two obstacles stop criteria 3 and 5: rows.py (criterion 3); share.py (criterion 5)

The second names each obstacle that stops a criterion as a pair of its place in the code and the
criterion it stops, the pairs split by `; `: its count in words, the criteria it stops, then each
place with `(criterion N)`, which a place may leave out when the line names one criterion. The
obstacle card of each pair has the title `PLACE stops criterion N`
(`### Obstacle 1: board/rows.py stops criterion 3`), so a pair's card is found by its place and its
criterion. When no grilling read the text the page shows, Lem writes the third form itself,
`Code check: none of this text (WHY)` (`code_grilled.py`). Which obstacle stops a criterion is
the session's judgment: this module reads the line's form, and `verdict_needs.py` matches it
with the grilling and the cards.
"""

import re

from lem.model.asks.number_words import number_of
from lem.records.base import Frozen

LINE = re.compile(r"^Code check:\s*(?P<said>\S.*)$")
REACHABLE = "Reachable as written"
STOPS = re.compile(
    r"^(?P<count>\w+)\s+obstacles?\s+stops?\s+criteri(?:on|a)\s+"
    r"(?P<numbers>\d+(?:\s*(?:,|and)\s*\d+)*)\s*:\s*(?P<places>\S.*)$",
    re.IGNORECASE,
)
PLACED = re.compile(r"^(?P<place>\S.*?)(?:\s*\(criterion\s+(?P<number>\d+)\))?$")
TITLE = re.compile(r"^(?P<place>\S.*?)\s+stops\s+criterion\s+(?P<number>\d+)$")
NUMBER = re.compile(r"\d+")
# A code mark of Markdown, which the line and a card's title may put round a place.
MARK = "`"
SEPARATOR = ";"
# The line Lem writes when no grilling read the text the page shows.
NONE = "Code check: none of this text ({why})"
FORM = (
    "write one line Code check: Reachable as written, or Code check: One obstacle stops "
    "criterion N: PLACE (for more, Code check: Two obstacles stop criteria N and M: PLACE "
    "(criterion N); PLACE (criterion M)), and an obstacle card ### Obstacle K: PLACE stops "
    "criterion N for each pair it names, then run lem ask put SLUG --criteria --cards FILE again"
)


class Pair(Frozen, frozen=True, kw_only=True):
    """One obstacle that stops a criterion: its place in the code, code marks left out, and
    the criterion's number."""

    place: str
    criterion: int

    def said(self) -> str:
        """The pair as a card's title names it: "board/rows.py stops criterion 3"."""
        return f"{self.place} stops criterion {self.criterion}"


class Verdict(Frozen, frozen=True, kw_only=True):
    """The line as the session wrote it, and the pairs it names: none for "Reachable as
    written"."""

    line: str
    pairs: tuple[Pair, ...] = ()


def bare(place: str) -> str:
    """`place` with its code marks and its outer spaces left out."""
    return place.replace(MARK, "").strip()


def placed_of(text: str, numbers: frozenset[int]) -> Pair | None:
    """The pair one place of the line names: its own `(criterion N)`, or the one criterion
    `numbers` holds; None when it names no place, or names none of them."""
    found = PLACED.match(text.strip())
    place = "" if found is None else bare(found["place"])
    own = None if found is None else found["number"]
    if not place or (own is None and len(numbers) != 1):
        return None
    criterion = min(numbers) if own is None else int(own)
    return Pair(place=place, criterion=criterion)


def pairs_of(found: re.Match[str]) -> tuple[Pair, ...] | None:
    """The pairs the line's obstacle form names, or None when its count, its criteria and its
    places do not agree, or it names one pair twice."""
    numbers = frozenset(map(int, NUMBER.findall(found["numbers"])))
    places = found["places"].removesuffix(".").split(SEPARATOR)
    pairs = tuple(placed_of(place, numbers) for place in places)
    named = tuple(pair for pair in pairs if pair is not None)
    agree = (
        len(named) == len(pairs) == number_of(found["count"])
        and len(set(named)) == len(named)
        and {pair.criterion for pair in named} == numbers
    )
    return named if agree else None


def verdict_of(line: str) -> Verdict | None:
    """The line read, or None when it has neither form."""
    found = LINE.match(line.strip())
    if found is None:
        return None
    said = found["said"].strip()
    if said.removesuffix(".").casefold() == REACHABLE.casefold():
        return Verdict(line=line.strip())
    stops = STOPS.match(said)
    pairs = None if stops is None else pairs_of(stops)
    if pairs is None:
        return None
    return Verdict(line=line.strip(), pairs=pairs)


def card_pair(title: str) -> Pair | None:
    """The pair an obstacle card's title names, `PLACE stops criterion N`, or None."""
    found = TITLE.match(bare(title).removesuffix("."))
    if found is None:
        return None
    number = int(found["number"])
    return Pair(place=bare(found["place"]), criterion=number)
