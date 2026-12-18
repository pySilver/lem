"""Criterion 6 of docs/plans/2026-12-08-landing-stops-at-its-first-red-level.md: a landing runs
the six fast levels and the task's own case files of journeys and browser, those its diff changes
or adds, and no whole slow level."""

from typing import TYPE_CHECKING

import pytest

import levels
from unit.core.scratch import (
    CARDS,
    choice_of,
)

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("changed", "names", "files"),
    [
        pytest.param(
            CARDS,
            ("gates", "unit", "model", "histories", "contract", "hooks"),
            (),
            id="no-slow-case-file",
        ),
        pytest.param(
            # Step 3 of criterion 6: the branch changes one browser case file.
            ("tests/browser/test_close_refresh.py", *CARDS),
            (*levels.FAST, "browser"),
            (("browser", ("tests/browser/test_close_refresh.py",)),),
            id="one-browser-case-file",
        ),
        pytest.param(
            (
                "tests/journeys/test_night.py",
                "tests/browser/test_close_refresh.py",
                "tests/journeys/landing/test_merge.py",
            ),
            (*levels.FAST, "journeys", "browser"),
            (
                (
                    "journeys",
                    (
                        "tests/journeys/landing/test_merge.py",
                        "tests/journeys/test_night.py",
                    ),
                ),
                ("browser", ("tests/browser/test_close_refresh.py",)),
            ),
            id="journeys-and-browser-case-files",
        ),
    ],
)
def test_a_landing_runs_the_fast_levels_and_only_the_slow_case_files_its_diff_changes(
    tmp_path: Path,
    changed: tuple[str, ...],
    names: tuple[str, ...],
    files: tuple[tuple[str, tuple[str, ...]], ...],
) -> None:
    choice = choice_of(tmp_path, *changed)
    assert choice.names == names
    assert choice.files == files
