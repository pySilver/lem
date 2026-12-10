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
    PASSED,
    PASSING,
    UNIT_STOP,
    choice_of,
    full_scratch,
    green,
    landing_scratch,
    ran_levels,
    recorded,
    run_entry,
    run_merged,
    unit_failed,
)

if TYPE_CHECKING:
    from pathlib import Path

# A unit case that fails, beside the unit level's case that passes.
FAILING = "def test_fail():\n    raise AssertionError('unit fails')\n"


def test_a_landing_that_stops_at_unit_names_each_failed_case_and_each_level_after_it(
    tmp_path: Path,
) -> None:
    # The case of criterion 1: the branch changes the case file tests/journeys/landing/
    # test_merge.py and breaks the unit level, and the run stops there.
    choice = choice_of(tmp_path, "tests/journeys/landing/test_merge.py")
    ran = [*green("gates"), unit_failed()]
    assert levels.landing_line(ran, choice, 0) == (
        f"{UNIT_STOP}did not run: model, histories, contract, hooks, "
        "journeys (tests/journeys/landing/test_merge.py); "
        f"{AT_NIGHT}; against origin/main"
    )


def test_a_failed_case_of_a_folder_beside_its_level_is_named_with_its_level(
    tmp_path: Path,
) -> None:
    # The ledger's folder runs in the unit level (`BESIDE`), and its cases' names start with it.
    choice = choice_of(tmp_path, "skills/lem/stages/land.md")
    unit = levels.Ended(
        "unit",
        1,
        {**PASSED, "collected": 2, "failed": 1},
        cases=("ledger.test_ledger.test_one",),
    )
    assert "; failed: ledger.test_ledger.test_one (unit); " in levels.landing_line(
        [*green("gates"), unit], choice, 0
    )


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
    assert [line for line in said if line.startswith("level ")] == [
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


def test_a_failed_case_fails_the_full_run_and_the_later_levels_still_run(
    tmp_path: Path,
) -> None:
    # Step 5 of criterion 1: the stop is a landing's alone.
    full_scratch(
        tmp_path,
        {
            "unit/test_a.py": PASSING,
            "model/test_b.py": (
                f"{PASSING}\ndef test_fail():\n    raise AssertionError('model fails')\n"
            ),
            "histories/test_c.py": PASSING,
            "hooks/test_d.py": PASSING,
            "browser/test_e.py": PASSING,
        },
    )
    ran = run_entry(tmp_path, "--level", "full")
    assert ran.returncode == 1, ran.stdout + ran.stderr
    said = ran.stdout.splitlines()
    assert "FAIL model.test_b.test_fail: AssertionError: model fails" in said
    assert [line for line in said if line.startswith("level ")][2:] == [
        "level model: collected 2, passed 1, skipped 0, failed 1",
        "level histories: collected 1, passed 1, skipped 0, failed 0",
        "level contract: no folder, not run",
        "level journeys: no folder, not run",
        "level hooks: collected 1, passed 1, skipped 0, failed 0",
        "level browser: collected 1, passed 1, skipped 0, failed 0",
    ]
    assert said[-1] == "total: collected 7, passed 6, skipped 0, failed 1 (model 1)"
