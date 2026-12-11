"""Criterion 1 of docs/plans/2026-12-08-landing-stops-at-its-first-red-level.md: a landing stops
at its first level that fails or has no result, and its last line gives the counts of each level
that ran, each failed case with its level, each level with no result and why, and each level that
did not run, the task's own slow case files among them; a full run still runs every level after
a failure."""

from typing import TYPE_CHECKING

import levels
from unit.core.scratch import (
    AT_NIGHT,
    FAST_NAMES,
    ONE,
    choice_of,
    green,
    landing_scratch,
    ran_levels,
    recorded,
    run_merged,
    untimed,
)

if TYPE_CHECKING:
    from pathlib import Path

# A unit case that fails, beside the unit level's case that passes.
FAILING = "def test_fail():\n    raise AssertionError('unit fails')\n"


def test_a_level_with_no_result_stops_the_run_and_the_levels_after_it_do_not_run(
    tmp_path: Path,
) -> None:
    choice = choice_of(
        tmp_path, "tests/journeys/test_night.py", "tests/browser/test_close_refresh.py"
    )
    gone = levels.Ended("journeys", 1, why="no completed mark")
    assert gone.failed
    assert levels.landing_line([*green(*levels.FAST), gone], choice, 0) == (
        "total: collected 6, passed 6, skipped 0, failed 0, no result 1 (journeys); "
        f"ran {FAST_NAMES}; no result: journeys (no completed mark); "
        "did not run: browser (tests/browser/test_close_refresh.py); "
        f"{AT_NIGHT}; against origin/main"
    )
    # A fast level with no folder names that as its why.
    lost = levels.Ended("model", 1, why="no folder")
    assert levels.landing_line([*green("gates", "unit"), lost], choice, 0) == (
        "total: collected 2, passed 2, skipped 0, failed 0, no result 1 (model); "
        f"ran gates ({ONE}), unit ({ONE}); no result: model (no folder); "
        "did not run: histories, contract, hooks, journeys (tests/journeys/test_night.py), "
        "browser (tests/browser/test_close_refresh.py); "
        f"{AT_NIGHT}; against origin/main"
    )


def test_a_landing_stops_at_its_first_failed_level_and_names_what_did_not_run(
    tmp_path: Path,
) -> None:
    # The case of criterion 1: the branch changes the case file tests/journeys/landing/
    # test_merge.py, which reaches the journeys level, and breaks one case of the unit level.
    landing_scratch(
        tmp_path,
        {"tests/journeys/landing/test_merge.py": recorded("journeys", 2)},
        files={"unit/test_broken.py": FAILING},
    )
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 1, ran.stdout
    assert [level for level, _, _ in ran_levels(tmp_path)] == ["gates", "unit"]
    said = ran.stdout.splitlines()
    assert "FAIL unit.test_broken.test_fail: AssertionError: unit fails" in said
    assert untimed(said) == [
        f"level gates: {ONE}",
        "level unit: collected 2, passed 1, skipped 0, failed 1",
    ]
    assert said[-1] == (
        "total: collected 3, passed 2, skipped 0, failed 1 (unit 1); "
        f"ran gates ({ONE}), unit (collected 2, passed 1, skipped 0, failed 1); "
        "failed: unit.test_broken.test_fail; "
        "did not run: model, histories, contract, hooks, "
        "journeys (tests/journeys/landing/test_merge.py); "
        f"{AT_NIGHT}; against origin/main"
    )
