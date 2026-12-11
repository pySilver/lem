"""The findings a review gives `file` to place: the defects it saw outside the change, as its
record lists them under `outside`, then the shoulds of the change it calls over the bar, under
`should_items`. Each gets its number (`r2.1`, by the attempt and its place in that order) and
keeps the review's call by the bar (`land.defects_of` on `main`).

A call under the bar or cheap says why; an `open` item is a file of the backlog folder at the
base, or an item another open task's branch adds, named `SLUG:PATH`
(`model/landing/elsewhere.py`), which holds the same defect, so that no second item is filed
for it. A should under the bar or cheap is only counted in `should`, never listed, and each
listed one counts there too.
"""

from typing import Final, Literal

from lem.kernel.errors import Refusal
from lem.model.landing.item_names import slug_of
from lem.model.landing.review_said import Outside, Said, defects
from lem.records.base import Frozen
from lem.records.landing.review import Finding

CALLED = (("under", "under the bar"), ("cheap", "cheap"))
CODE = "outside"
SHOULD: Final = "should"
FIX = "the review writes the defect as prompts/review.md, step 5, says"


class Entry(Frozen, frozen=True, kw_only=True):
    """One finding to place: its number, its level (a defect outside the change is a `nit`,
    as `main` kept it), and what the review wrote of it."""

    number: str
    level: Literal["nit", "should"]
    found: Outside

    def named(self) -> str:
        """The finding by its kind and number, as a refusal names it."""
        noun = SHOULD if self.level == SHOULD else "defect"
        return f"the {noun} {self.number}"

    def placed(self) -> str:
        """The finding by its kind, number and place."""
        where = "of the change" if self.level == SHOULD else "outside the change"
        return f"{self.named()} {where}"


def number(said: Said, place: int) -> str:
    """The number of the finding at `place` (from 1) of the attempt's list."""
    return f"r{said.attempt}.{place}"


def entries(said: Said) -> tuple[Entry, ...]:
    """The defects outside the change, then the shoulds over the bar, each with its number."""
    listed = (
        *(("nit", found) for found in defects(said)),
        *((SHOULD, found) for found in said.should_items),
    )
    return tuple(
        Entry(number=number(said, place), level=level, found=found)
        for place, (level, found) in enumerate(listed, 1)
    )


def findings(said: Said) -> tuple[Finding, ...]:
    """The findings `file` places, each a finding of its number."""
    return tuple(
        Finding(
            id=entry.number,
            level=entry.level,
            where=entry.found.where,
            title=entry.found.title,
            what=entry.found.what,
            against=entry.found.against,
            why=entry.found.why,
            open=entry.found.open,
        )
        for entry in entries(said)
    )


def one_refused(entry: Entry, folder: str, held: frozenset[str]) -> Refusal | None:
    """Why one finding to place cannot be filed or named; `held` are the keys of the open
    items: each file of the base, and each item of another open branch."""
    found = entry.found
    if not slug_of(found.title):
        why = f'the title of {entry.named()} ("{found.title}") has no word for a file name'
        return Refusal(CODE, why, FIX)
    if entry.level == SHOULD and found.against != "over":
        return Refusal(
            CODE,
            f'{entry.placed()} ("{found.title}") is {found.against}, and `should_items` '
            "lists only the shoulds over the bar",
            'the review writes it with `bar` "over", or leaves it out of `should_items` and '
            "counts it in `should` alone",
        )
    how = dict(CALLED).get(found.against)
    if how is not None and found.why is None:
        return Refusal(
            CODE,
            f'{entry.placed()} ("{found.title}") is {found.against}, '
            f"and has no `why`: one line that says why it is {how}",
            FIX,
        )
    if found.open is not None and found.open not in held:
        return Refusal(
            CODE,
            f'`open` of {entry.placed()} ("{found.title}") is '
            f"{found.open!r}, which is no file of the backlog folder {folder} at the base "
            "and no item another open task's branch adds",
            "`open` is the path of an item of the base that holds the same defect, as "
            "`backlog` in the file that `lists` of the review's brief names gives it, or the "
            "`open` of an item of `elsewhere` there, or it is left out",
        )
    return None


def uncounted(said: Said) -> Refusal | None:
    """Why the shoulds over the bar outnumber the shoulds the record counts."""
    listed = len(said.should_items)
    if listed <= said.should:
        return None
    return Refusal(
        CODE,
        f"`should_items` lists {listed} shoulds over the bar, and `should` counts "
        f"{said.should}",
        "each should of `should_items` counts in `should` too",
    )


def refused(said: Said, folder: str, held: frozenset[str]) -> Refusal | None:
    """The refusal of the first finding to place that cannot be filed or named, or of shoulds
    the record does not count; `held` are the keys of the open items."""
    found = (one_refused(entry, folder, held) for entry in entries(said))
    return next(filter(None, found), None) or uncounted(said)
