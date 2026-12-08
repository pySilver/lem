"""Criterion 6 of docs/plans/2026-12-08-landing-stops-at-its-first-red-level.md: a landing runs
the six fast levels and the task's own case files of journeys and browser, those its diff changes
or adds and the checkout holds, and no whole slow level; its browser case files run under the
browser lock; and its last line names the levels that ran, each slow one with its case files, and
says that journeys and browser run each night and before a release."""

import re
import time
import tomllib
from typing import TYPE_CHECKING

import pytest

import levels
from lem.app.landing import checks_serial
from unit.core.scratch import (
    AT_NIGHT,
    CARDS,
    FAST_NAMES,
    FAST_RAN,
    ONE,
    ROOT,
    UNIT_STOP,
    all_green,
    choice_of,
    green,
    landing_scratch,
    ran_levels,
    recorded,
    run_merged,
    serial_lock,
    start_entry,
    unit_failed,
    wait_for,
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


@pytest.mark.parametrize(
    "path",
    [
        # The test entry, its fakes and its fixtures, which every level's cases take.
        "tests/levels.py",
        "tests/__main__.py",
        "tests/conftest.py",
        "tests/fakes/repo.py",
        "tests/fixtures/board/moments.py",
        # What the browser cases open: a page of the site, the board, what both read.
        "docs/board.md",
        "landing/index.html",
        "skills/lem/assets/board.css",
        "src/lem/board/pages/render.py",
        "uv.lock",
        # A helper of a slow level's folder, which is no case file.
        "tests/browser/conftest.py",
        "tests/browser/board_ui.py",
        "tests/journeys/conftest.py",
        "tests/journeys/agent.py",
        # A folder whose name only starts as a slow level's does.
        "tests/journeys_old/test_x.py",
    ],
)
def test_no_change_but_a_slow_case_file_brings_a_slow_case_into_a_landing(
    tmp_path: Path, path: str
) -> None:
    assert choice_of(tmp_path, path, *CARDS) == choice_of(tmp_path, *CARDS)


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


def test_a_case_file_is_one_pytest_collects_and_the_checkout_holds(
    tmp_path: Path,
) -> None:
    for path in (
        "tests/journeys/landing/test_added.py",
        "tests/browser/testkeys.py",
        "tests/browser/helper.py",
    ):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text("")
    diff = levels.Diff(
        "origin/main",
        (
            "tests/browser/helper.py",
            "tests/browser/testkeys.py",
            # A case file the task removed is not there to run.
            "tests/journeys/test_removed.py",
            "tests/journeys/landing/test_added.py",
        ),
    )
    assert levels.chosen(diff, tmp_path).files == (
        ("journeys", ("tests/journeys/landing/test_added.py",)),
        ("browser", ("tests/browser/testkeys.py",)),
    )


def test_the_case_files_of_a_slow_level_are_those_pytest_collects() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    pytest_options = pyproject["tool"]["pytest"]["ini_options"]
    assert pytest_options["python_files"] == [levels.CASE_FILES]


def test_the_last_line_names_the_levels_that_ran_and_that_journeys_and_browser_run_at_night(
    tmp_path: Path,
) -> None:
    # Step 4 of criterion 6.
    choice = choice_of(tmp_path, *CARDS)
    assert levels.landing_line(all_green(choice), choice, 0) == (
        "total: collected 6, passed 6, skipped 0, failed 0; "
        f"ran {FAST_NAMES}; {AT_NIGHT}; against origin/main"
    )
    assert levels.AT_NIGHT == AT_NIGHT


def test_the_last_line_names_the_case_files_of_each_slow_level_that_ran(
    tmp_path: Path,
) -> None:
    choice = choice_of(
        tmp_path,
        "tests/journeys/test_night.py",
        "tests/journeys/landing/test_merge.py",
        "tests/browser/test_close_refresh.py",
    )
    assert levels.landing_line(all_green(choice), choice, 0) == (
        "total: collected 8, passed 8, skipped 0, failed 0; "
        f"ran {FAST_NAMES}, journeys (tests/journeys/landing/test_merge.py, "
        f"tests/journeys/test_night.py: {ONE}), "
        f"browser (tests/browser/test_close_refresh.py: {ONE}); "
        f"{AT_NIGHT}; against origin/main"
    )
    # A wait for the browser lock is named when it was one.
    ran = all_green(choice)
    assert levels.landing_line(ran, choice, 0.4).endswith("; against origin/main")
    assert levels.landing_line(ran, choice, 75.4).endswith(
        "; against origin/main; waited 75 s for the browser lock"
    )


def test_a_diff_the_landing_cannot_read_runs_the_fast_levels_and_says_what_repairs_it() -> (
    None
):
    why = (
        "it could not read the base origin/main (git merge-base: fatal: Not a valid "
        "object name origin/main), and git fetch origin repairs that"
    )
    choice = levels.chosen(levels.Diff("origin/main", None, why), ROOT)
    assert choice.names == levels.FAST
    unread = f"no journey or browser case file of the task ran: {why}"
    assert levels.landing_line(all_green(choice), choice, 0) == (
        f"total: collected 6, passed 6, skipped 0, failed 0; ran {FAST_NAMES}; "
        f"{AT_NIGHT}; {unread}"
    )
    # A stop says the same after the levels that did not run.
    assert levels.landing_line([*green("gates"), unit_failed()], choice, 0) == (
        f"{UNIT_STOP}did not run: model, histories, contract, hooks; {AT_NIGHT}; {unread}"
    )


def test_a_landing_of_the_app_and_a_fixture_runs_the_fast_levels_and_no_slow_case(
    tmp_path: Path,
) -> None:
    # Steps 1, 2 and 4 of criterion 6: the branch changes the app and a fixture, and no case
    # file of tests/journeys/ or tests/browser/.
    landing_scratch(
        tmp_path,
        {
            "src/lem/board/views/cards.py": "CARDS = 1\n",
            "tests/fixtures/board.py": "BOARD = 1\n",
        },
    )
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 0, ran.stdout
    assert [level for level, _, _ in ran_levels(tmp_path)] == FAST_RAN
    said = ran.stdout.splitlines()
    assert [line for line in said if line.startswith("level ")] == [
        f"level {name}: collected 1, passed 1, skipped 0, failed 0" for name in FAST_RAN
    ]
    assert said[-1] == (
        "total: collected 6, passed 6, skipped 0, failed 0; "
        f"ran {FAST_NAMES}; {AT_NIGHT}; against origin/main"
    )


def test_a_landing_runs_the_tasks_own_journey_case_file_and_no_other_slow_case(
    tmp_path: Path,
) -> None:
    # The scratch's journeys level holds tests/journeys/test_journeys.py too, and its browser
    # level two cases: none of them runs, nor a browser case for a page.
    landing_scratch(
        tmp_path,
        {
            "tests/journeys/landing/test_merge.py": recorded("journeys", 2),
            "tests/journeys/conftest.py": "",
            "docs/board.md": "a page\n",
        },
    )
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 0, ran.stdout
    cases = ran_levels(tmp_path)
    assert [level for level, _, _ in cases] == [*FAST_RAN, "journeys", "journeys"]
    # The journey case file runs on the journeys level's workers.
    for _, worker, workers in cases[len(FAST_RAN) :]:
        assert (worker[:2], workers) == ("gw", "4"), cases
    assert ran.stdout.splitlines()[-1] == (
        "total: collected 8, passed 8, skipped 0, failed 0; "
        f"ran {FAST_NAMES}, journeys (tests/journeys/landing/test_merge.py: collected 2, "
        f"passed 2, skipped 0, failed 0); {AT_NIGHT}; against origin/main"
    )


def test_a_landing_waits_for_the_browser_lock_and_says_whom_it_waits_for(
    tmp_path: Path,
) -> None:
    # Step 3 of criterion 6: the branch changes one browser case file, which runs under the
    # browser lock; the scratch's two other cases of the browser level do not run.
    landing_scratch(
        tmp_path, {"tests/browser/test_close_refresh.py": recorded("browser", 2)}
    )
    lock = serial_lock(tmp_path)
    with checks_serial.holding(lock, "the browser level of another task"):
        entry = start_entry(tmp_path, "--level", "landing")
        assert entry.stderr is not None
        waits = wait_for(entry.stderr, "this one waits", 180)
        assert "the browser level of another task" in waits, waits
        assert entry.poll() is None
        assert "browser" not in [level for level, _, _ in ran_levels(tmp_path)]
        # Held for over a second after the wait began, so the line names the wait.
        time.sleep(1.5)
    with entry:
        output, _ = entry.communicate(timeout=120)
    assert entry.returncode == 0, output
    assert [level for level, _, _ in ran_levels(tmp_path)] == [
        *FAST_RAN,
        "browser",
        "browser",
    ]
    last = output.splitlines()[-1]
    assert re.fullmatch(
        "total: collected 8, passed 8, skipped 0, failed 0; "
        rf"ran {re.escape(FAST_NAMES)}, browser \(tests/browser/test_close_refresh.py: "
        r"collected 2, passed 2, skipped 0, failed 0\); "
        rf"{AT_NIGHT}; against origin/main; waited [1-9]\d* s for the browser lock",
        last,
    ), last
