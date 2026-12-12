"""What Lem did not name as broken by the base stays frozen in the polish pass (criterion 4 of
`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 1 (b) and (c), and
questions 1 and 6 of its talk): with criterion 1's test named, `polish.frozen` keeps the files of
every other criterion's test, a file of another criterion's test that a repair added to the named
line, and the plan, whose change is anything more than files added to a named test's line. A
test named before the current pass started, in an earlier round, is frozen again (decision 16 of
the task's record)."""

from datetime import timedelta

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.model.landing import polish
from unit.landing.broke import (
    LINE_FILES,
    PLAN,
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


def test_a_green_criterion_s_test_stays_frozen_when_another_is_named() -> None:
    frozen = polish.frozen(polishing(entry(2, WORDS)))
    assert {"tests/seats.sh", "tests/seat_rows.sh", "tests/lines.sh", PLAN} <= set(
        frozen
    )


@pytest.mark.parametrize("change", CHANGES.values(), ids=CHANGES.keys())
def test_a_plan_change_beyond_files_added_to_a_named_line_is_frozen(
    change: tuple[str, str],
) -> None:
    was, now = change
    assert was in START
    tip = START.replace(was, now)
    assert PLAN in polish.frozen(polishing(entry(1, SEATS)), start=START, tip=tip)


def test_a_test_named_before_the_current_pass_started_is_frozen_again() -> None:
    earlier = replace(entry(2, WORDS), at=MOMENT - timedelta(seconds=1))
    assert WORD_FILES[0] in polish.frozen(polishing(earlier))


def test_another_criterion_s_file_added_to_a_named_line_stays_frozen() -> None:
    tip = START.replace(SEAT_LINE, f"{SEAT_LINE}, `{WORD_FILES[0]}`")
    frozen = polish.frozen(polishing(entry(1, SEATS)), start=START, tip=tip)
    assert WORD_FILES[0] in frozen
    assert LINE_FILES[0] in frozen
