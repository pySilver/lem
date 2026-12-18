"""What Lem did not name as broken by the base stays frozen in the polish pass (criterion 4 of
`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 1 (b) and (c), and
questions 1 and 6 of its talk), by the units the change adds: with criterion 1's test named,
`polish_plan.opened` keeps the plan frozen for a change that is more than files added to the
named test's line, and opens no file of another criterion's test that a repair added to that
line; `polish.current` leaves out a test named before the current pass started, in an earlier
round (decision 16 of the task's record); and `base_broken.listed` keeps the files Lem first
named a test with, so that a second naming after a repair grew its line opens no file of another
criterion's test."""

from datetime import timedelta

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.model.landing import base_broken, polish, polish_plan
from unit.landing.broke import (
    LINE_FILES,
    PLAN,
    SEAT_FILES,
    SEAT_LINE,
    SEATS,
    START,
    WORD_FILES,
    WORD_LINE,
    WORDS,
    entry,
    polishing,
)

# Each change of the plan that is more than files added to the named test's line.
CHANGES = {
    "named-line-lost-its-command": (
        SEAT_LINE,
        SEAT_LINE.replace(SEATS, "sh tests/seat.sh"),
    ),
    "named-line-lost-a-file": (
        SEAT_LINE,
        SEAT_LINE.replace(", `tests/seat_rows.sh`", ""),
    ),
    "test-line-added": (
        SEAT_LINE,
        f"{SEAT_LINE}\n   - test: `sh tests/new.sh` in `tests/new.sh`",
    ),
    "named-line-removed": (f"{SEAT_LINE}\n", ""),
    "criterion-words": (
        "1. A new task gets the default seats.",
        "1. A new task gets seats.",
    ),
    "criterion-case": ("   2. The task's record", "   2. The task's own record"),
    "line-of-a-criterion-not-named": (WORD_LINE, f"{WORD_LINE}, `tests/conftest.sh`"),
    "line-outside-the-criteria": (
        "1. The seats by default.",
        "1. The seats by default, now.",
    ),
}
# The named line with a file of criterion 2's test added by a repair.
GROWN = START.replace(SEAT_LINE, f"{SEAT_LINE}, `{WORD_FILES[0]}`")


@pytest.mark.parametrize(
    ("change", "opened"),
    [
        *(pytest.param(change, None, id=name) for name, change in CHANGES.items()),
        pytest.param(
            (SEAT_LINE, f"{SEAT_LINE}, `{WORD_FILES[0]}`"),
            (),
            id="another-criterion-s-file-added-to-a-named-line",
        ),
    ],
)
def test_a_plan_change_beyond_files_added_to_a_named_line_is_frozen(
    change: tuple[str, str], opened: tuple[str, ...] | None
) -> None:
    was, now = change
    assert was in START
    tip = START.replace(was, now)
    assert polish_plan.opened(START, tip, (entry(1, SEATS),), PLAN) == opened


def test_a_test_named_before_the_current_pass_started_is_frozen_again() -> None:
    earlier = replace(entry(2, WORDS), at=MOMENT - timedelta(seconds=1))
    assert polish.current(polishing(earlier)) == ()
    assert polish.current(polishing(entry(2, WORDS))) == (entry(2, WORDS),)


def test_a_second_naming_after_a_grown_line_opens_no_other_criterion_s_file() -> None:
    first = polishing(entry(1, SEATS))
    again = replace(entry(1, SEATS), files=(*SEAT_FILES, WORD_FILES[0]))
    named = base_broken.listed(first, named=(again,))
    assert polish.current(named) == (entry(1, SEATS),)
    frozen = polish.frozen(named, start=START, tip=GROWN)
    assert WORD_FILES[0] in frozen
    assert LINE_FILES[0] in frozen
