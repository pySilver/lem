"""Criterion 6 of docs/plans/2026-12-08-landing-stops-at-its-first-red-level.md: a landing runs
the six fast levels and the task's own case files of journeys and browser, those its diff changes
or adds and the checkout holds, and no whole slow level; its browser case files run under the
browser lock; and its last line names the levels that ran, each slow one with its case files, and
says that journeys and browser run each night and before a release."""

from typing import TYPE_CHECKING

import levels
from unit.core.scratch import (
    CARDS,
    choice_of,
)

if TYPE_CHECKING:
    from pathlib import Path


def test_a_diff_that_changes_no_slow_case_file_runs_the_six_fast_levels_only(
    tmp_path: Path,
) -> None:
    choice = choice_of(tmp_path, *CARDS)
    assert choice.names == (
        "gates",
        "unit",
        "model",
        "histories",
        "contract",
        "hooks",
    )
    assert choice.files == ()


def test_a_changed_case_file_of_a_slow_level_runs_that_file_and_no_other_of_it(
    tmp_path: Path,
) -> None:
    # Step 3 of criterion 6: the branch changes one browser case file.
    choice = choice_of(tmp_path, "tests/browser/test_close_refresh.py", *CARDS)
    assert choice.names == (*levels.FAST, "browser")
    assert choice.files == (("browser", ("tests/browser/test_close_refresh.py",)),)
    both = choice_of(
        tmp_path,
        "tests/journeys/test_night.py",
        "tests/browser/test_close_refresh.py",
        "tests/journeys/landing/test_merge.py",
    )
    assert both.names == (*levels.FAST, "journeys", "browser")
    assert both.files == (
        (
            "journeys",
            ("tests/journeys/landing/test_merge.py", "tests/journeys/test_night.py"),
        ),
        ("browser", ("tests/browser/test_close_refresh.py",)),
    )
