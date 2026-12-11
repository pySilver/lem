"""Whether a commit only trims the plan for the tests a review named out of reach: it removes
only `- test:` lines of the named criteria in `## Acceptance criteria`, and adds only
`- no test:` lines under them (`app/landing/trim_carry.py`), by one alignment of the plan's
text before and after it (`trim_lines.steps_of`).
"""

from typing import TYPE_CHECKING, NamedTuple

from lem.model.criteria import lines, section
from lem.model.criteria.draft import NUMBERED
from lem.model.landing.trim_lines import EQUAL, REPLACE, rows_of, steps_of

if TYPE_CHECKING:
    from lem.model.landing.trim_lines import Step
    from lem.model.landing.trim_tests import Rows


class Sides(NamedTuple):
    """The plan before and after the commit, the criterion each older line stands under, and
    the criteria the review named."""

    old: Rows
    new: Rows
    under: tuple[int | None, ...]
    criteria: frozenset[int]


def owners(rows: Rows) -> tuple[int | None, ...]:
    """The number of the criterion each line of a plan stands under; None outside the
    criteria section and before its first criterion."""
    found: list[int | None] = []
    inside = False
    number: int | None = None
    for row in rows:
        if section.HEADING.match(row) or section.NEXT.match(row):
            inside, number = bool(section.HEADING.match(row)), None
        start = NUMBERED.match(row) if inside else None
        if start:
            number = int(start[1])
        found.append(number)
    return tuple(found)


def test_line(sides: Sides, at: int) -> bool:
    """Whether older line `at` is a `- test:` line of a named criterion."""
    if sides.under[at] not in sides.criteria:
        return False
    return bool(lines.TEST.match(sides.old[at]))


def added_under(sides: Sides, anchor: int, added: Rows) -> bool:
    """Whether the added lines are `- no test:` lines after a line of a named criterion."""
    if not added:
        return True
    if anchor < 0 or sides.under[anchor] not in sides.criteria:
        return False
    return all(lines.NO_TEST.match(row) for row in added)


def step_trimmed(sides: Sides, step: Step) -> bool:
    """Whether one step of the alignment only takes test lines and adds `- no test:` lines,
    of the named criteria."""
    if step.tag == EQUAL:
        return True
    anchor = step.first if step.tag == REPLACE else step.first - 1
    taken = range(step.first, step.last)
    if not all(test_line(sides, at) for at in taken):
        return False
    return added_under(sides, anchor, sides.new[step.start : step.stop])


def plan_trimmed(
    old_text: bytes | None, new_text: bytes | None, criteria: frozenset[int]
) -> bool:
    """Whether the newer plan is the older with only `- test:` lines of the named criteria
    removed and only `- no test:` lines added under them."""
    old, new = rows_of(old_text), rows_of(new_text)
    if old is None or new is None:
        return False
    sides = Sides(old=old, new=new, under=owners(old), criteria=criteria)
    return all(step_trimmed(sides, step) for step in steps_of(old, new))
