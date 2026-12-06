"""The numbers of the criteria a read flagged and of those the families answered differently
(`lem criteria read SLUG done --flagged-on N --split-on N`), checked against the read's counts:
each names a criterion read, once, the numbers flagged are as many as `--flagged` counts, and a
criterion split goes with a split (the decision on the read's two keys of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`).
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.model.criteria.reads import Found

OUTSIDE = "--flagged-on and --split-on name criteria read, 1 to --criteria"
TWICE = "--flagged-on and --split-on name each criterion once"
COUNTED = "--flagged counts the criteria --flagged-on names"
UNSPLIT = "--split-on goes with --split"


def twice(numbers: tuple[int, ...]) -> bool:
    """Whether `numbers` names a criterion more than once."""
    return len(set(numbers)) < len(numbers)


def outside(found: Found) -> bool:
    """Whether a number of `found` names no criterion read."""
    named = (*found.flagged_on, *found.split_on)
    return any(not 1 <= number <= found.criteria for number in named)


def numbered(found: Found) -> str | None:
    """Why the numbers of the criteria flagged or split of `found` do not add up, or None: each
    names a criterion read, once, and the numbers flagged, when given, are as many as
    `--flagged` counts."""
    wrongs = (
        (outside(found), OUTSIDE),
        (twice(found.flagged_on) or twice(found.split_on), TWICE),
        (len(found.flagged_on) not in {0, found.flagged}, COUNTED),
        (bool(found.split_on) and not found.split, UNSPLIT),
    )
    return next((why for wrong, why in wrongs if wrong), None)
