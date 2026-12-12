"""The one change of the plan a repair of a test the base broke may make in the polish pass:
files added to the test line of a test Lem named (`polish.frozen`; question 1 of the talk of
`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`).

The plan stays the task's contract. A repair that moves a part of a named test into another file
names that file on the test's line, and nothing else of the plan may differ: the criteria's
words, their cases, their order, their other test lines and every line outside the section. The
rule reads the plan's text at the pass's start and at the tip, line by line, so that each line
is the same or is a named test's line with files added; it runs no git and reads no file.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria.read import sheet_of

if TYPE_CHECKING:
    from collections.abc import Sequence

    from lem.records.criterion import Criterion, CriterionTest
    from lem.records.landing.start import BaseBroken


@dataclass(frozen=True, slots=True)
class Changed:
    """A test whose line differs between the pass's start and the tip: its criterion's number,
    and the test as each text reads it."""

    criterion: int
    was: CriterionTest
    now: CriterionTest

    def grown(self, named: Sequence[BaseBroken]) -> bool:
        """Whether it is a named test that kept its command and each of its files, and only
        gained files."""
        command = self.was.command
        held = any(
            entry.criterion == self.criterion and entry.command == command
            for entry in named
        )
        kept = set(self.was.files) <= set(self.now.files)
        return held and self.now.command == command and kept


def opened(
    start: str, tip: str, named: Sequence[BaseBroken], name: str
) -> tuple[str, ...] | None:
    """The files the plan at the tip added to the test lines of `named` that were no file of a
    criterion's test at the pass's start, when that is the plan's one change; None when the
    plan changed anything else, or when one of its texts has no criteria a reader can read."""
    was = read(start, name)
    now = read(tip, name)
    if was is None or now is None:
        return None
    tests = changed(was, now)
    # Each changed row is the line of one changed test, so no other line of the plan differs.
    if tests is None or moved(start, tip) != len(tests):
        return None
    if not all(test.grown(named) for test in tests):
        return None
    contract = contract_of(was)
    added = (path for test in tests for path in test.now.files)
    return tuple(dict.fromkeys(path for path in added if path not in contract))


def read(text: str, name: str) -> tuple[Criterion, ...] | None:
    """The criteria of the plan's text `text`; None when no reader can read them."""
    try:
        sheet = sheet_of(text, name)
    except Refusal:
        return None
    return sheet.criteria


def moved(start: str, tip: str) -> int | None:
    """How many lines differ between the two texts, line by line; None when their count of
    lines differs, since a line came or went."""
    rows = start.splitlines()
    tip_rows = tip.splitlines()
    if len(rows) != len(tip_rows):
        return None
    pairs = zip(rows, tip_rows, strict=True)
    return sum(one != other for one, other in pairs)


def contract_of(criteria: Sequence[Criterion]) -> set[str]:
    """Each file of a criterion's test in `criteria`."""
    return set().union(*(test.files for each in criteria for test in each.tests))


def changed(
    was: Sequence[Criterion], now: Sequence[Criterion]
) -> tuple[Changed, ...] | None:
    """Each test that differs between the two readings, in order; None when the criteria differ
    in their count or in the count of a criterion's tests."""
    if len(was) != len(now):
        return None
    found: list[Changed] = []
    for old, new in zip(was, now, strict=True):
        if len(old.tests) != len(new.tests):
            return None
        found.extend(
            Changed(criterion=old.number, was=one, now=other)
            for one, other in zip(old.tests, new.tests, strict=True)
            if one != other
        )
    return tuple(found)
