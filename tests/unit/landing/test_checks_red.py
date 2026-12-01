"""The rules of the check that each criterion's tests pass on the branch and fail on the base
(`model/landing/checks_red.py`): which test runs under the serial lock, which script file a test
starts and whether a worktree lacks it (`app/landing/checks_red_run.py`), what went wrong with a
test from its two exits, the refusals of a run that may not start or did not hold, and the
refusal of a test line that names a file the branch changed which is no test."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest

from lem.app.landing import checks_red_run
from lem.model.landing import checks_red
from lem.records.criterion import Criterion, CriterionTest
from lem.records.red import Inputs, Red, RedTest, WithoutTest

if TYPE_CHECKING:
    from pathlib import Path

TIP = "a" * 40
BASE = "b" * 40
FOUND = Inputs(tip=TIP, base=BASE)
MOMENT = datetime(2026, 11, 25, 10, 0, tzinfo=UTC)
TESTED = Criterion(
    number=1,
    text="the login works",
    tests=(CriterionTest(command="sh tests/login.sh", files=("tests/login.sh",)),),
)
UNTESTED = Criterion(number=2, text="the README says so")
REASONED = Criterion(
    number=3, text="the colors stay", no_test="no test can see a color"
)


@pytest.mark.parametrize(
    ("command", "serial"),
    [
        ("npx playwright test", ("npx playwright",)),
        ("npx playwright test e2e/a.spec.ts", ("npx playwright",)),
        ("sh tests/e2e/export.sh", ("sh tests/e2e",)),
        ("sh tests/e2e/export.sh", ("sh tests/e2e/",)),
        ("sh tests/unit.sh", ("make e2e", "sh tests/unit.sh")),
        ("sh 'tests/e2e/a b.sh'", ("sh tests/e2e",)),
        ("pytest tests/unit", ("pytest",)),
        ("uv run pytest tests/cacheX/a.py", ("uv run pytest tests/cacheX/",)),
    ],
)
def test_a_test_needs_the_serial_lock_when_its_words_start_with_a_serial_line(
    command: str, serial: tuple[str, ...]
) -> None:
    assert checks_red.Command(command).needs_serial(serial)


@pytest.mark.parametrize(
    ("command", "serial"),
    [
        ("npx play test", ("npx playwright",)),
        ("npx playwright", ("npx play",)),
        ("sh tests/e2e-other/export.sh", ("sh tests/e2e",)),
        ("bash tests/e2e/export.sh", ("sh tests/e2e",)),
        ("sh", ("sh tests/e2e",)),
        ("sh 'tests/e2e/unclosed.sh", ("sh tests/e2e",)),
        ("sh tests/e2e/a.sh", ("sh 'tests/e2e",)),
        ("sh tests/e2e/a.sh", ("",)),
        ("sh tests/e2e/a.sh", ()),
    ],
)
def test_a_test_whose_words_start_with_no_serial_line_runs_without_the_lock(
    command: str, serial: tuple[str, ...]
) -> None:
    assert not checks_red.Command(command).needs_serial(serial)


@pytest.mark.parametrize(
    ("command", "script"),
    [
        ("sh tests/a.sh", "tests/a.sh"),
        ("/bin/bash -e tests/a.sh --flag", "tests/a.sh"),
        ("bash -o pipefail tests/a.sh", "tests/a.sh"),
        ("bash +o pipefail tests/a.sh", "tests/a.sh"),
        ("zsh -- -odd.sh", "-odd.sh"),
        ("sh -c 'exit 1'", None),
        ("sh -ec 'exit 1'", None),
        ("sh -", None),
        ("bash --login a.sh", None),
        ("sh -e", None),
        ("sh --", None),
        ("python3 -W", None),
        ("python3 tests/a.py", "tests/a.py"),
        ("python -I -B tests/a.py", "tests/a.py"),
        ("python3.14 -IB tests/a.py", "tests/a.py"),
        ("python3 -m pytest tests", None),
        ("python3 -Im pytest", None),
        ("python3 -c 'print(1)'", None),
        ("python3 -", None),
        ("python3 --version", None),
        ("python3 -W ignore tests/a.py", "tests/a.py"),
        ("python3 -Wignore::DeprecationWarning tests/a.py", "tests/a.py"),
        ("python3 -X dev tests/a.py", "tests/a.py"),
        ("python3 -IX dev tests/a.py", "tests/a.py"),
        ("python3 --check-hash-based-pycs never tests/a.py", "tests/a.py"),
        ("python3 -- tests/a.py", "tests/a.py"),
        ("pythonista a.py", None),
        ("node a.js", None),
        ("make test", None),
        ("", None),
        ("sh 'unclosed", None),
    ],
)
def test_the_script_file_a_shell_or_python_starts_is_named(
    command: str, script: str | None
) -> None:
    assert checks_red.Command(command).script() == script


@pytest.mark.parametrize(
    ("command", "files"),
    [
        ("sh tests/a.sh", ("tests/a.sh",)),
        ("bash tests", ("tests",)),
        ("python3 tests/a.py", ("tests/a.py", "tests/a.py/__main__.py")),
        (".venv/bin/python -I -B tests --level unit", ("tests", "tests/__main__.py")),
        ("python3 -m pytest tests", ()),
        ("make test", ()),
    ],
)
def test_python_s_script_may_be_a_folder_that_holds_a_main_and_a_shell_s_only_a_file(
    command: str, files: tuple[str, ...]
) -> None:
    assert checks_red.Command(command).script_files() == files


def test_a_folder_is_a_lacked_script_unless_python_runs_its_main(
    tmp_path: Path,
) -> None:
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "__main__.py").write_text("")
    (tmp_path / "bare").mkdir()
    commands = (
        ".venv/bin/python -I -B tests --level unit",
        "python3 bare",
        "sh tests",
        "python3 -m pytest",
    )
    tests = tuple(RedTest(criterion=1, command=command) for command in commands)
    assert checks_red_run.lacking(tests, tmp_path) == (None, "bare", "tests", None)


@pytest.mark.parametrize(
    ("green", "red", "lacked", "start"),
    [
        (0, 1, None, None),
        (0, 2, None, None),
        (1, 1, None, "fails in a fresh worktree of the branch (exit 1)."),
        (0, 0, None, "passes on the base commit too, so it does not test the change"),
        (0, 127, None, "does not start on the base commit (exit 127), so"),
        (0, 126, None, "does not start on the base commit (exit 126), so"),
        (
            0,
            2,
            "tests/a.sh",
            (
                "does not start on the base commit (exit 2: its script file tests/a.sh is "
                "not on the base commit), so"
            ),
        ),
    ],
)
def test_a_test_holds_when_it_passes_on_the_branch_and_fails_where_it_started_on_the_base(
    green: int, red: int, lacked: str | None, start: str | None
) -> None:
    problem = checks_red.problem_of(green, red, lacked)
    if start is None:
        assert problem is None
    else:
        assert problem is not None
        assert problem.startswith(start)


def test_a_test_that_fails_on_the_branch_names_checks_setup() -> None:
    problem = checks_red.problem_of(1, 1, None)
    assert problem is not None
    assert problem == (
        "fails in a fresh worktree of the branch (exit 1). If it passes in the "
        "task's worktree, it needs something a fresh one lacks: put the commands that "
        "make it into checks.setup of .lem/settings.toml"
    )
    kept = checks_red.problem_of(1, 1, None, "/state/tasks/a/red/criterion-1.1-abc.log")
    assert kept is not None
    assert kept.startswith(
        "fails in a fresh worktree of the branch (exit 1; what it printed is in "
        "/state/tasks/a/red/criterion-1.1-abc.log). If it passes"
    )
    assert checks_red.problem_of(0, 1, None, "/state/tasks/a/red/x.log") is None
    missing = checks_red.problem_of(0, 2, "tests/login.sh")
    assert missing == (
        "does not start on the base commit (exit 2: its script file tests/login.sh is not "
        "on the base commit), so its failure there proves nothing. If what the base lacks "
        "is a helper of the test, name it among the criterion's files, at a test's path, "
        "and never a source file the branch changed; if what is absent is the change "
        "itself, make the test fail on it and not stop before it"
    )


def test_the_fix_of_a_test_that_passes_on_the_base_too_names_no_source_file() -> None:
    # criteria-wait-line-says-it-waits, 2026-11-30: the line named the changed source file
    # beside the test, and the old fix sent the builder to name every file the test needs.
    problem = checks_red.problem_of(0, 0, None)
    assert problem == (
        "passes on the base commit too, so it does not test the change. Name only the test "
        "files and the test helpers on its line, never a source file the branch changed: "
        "laid over the base commit, that file carries the change there"
    )


def test_the_tests_and_the_criteria_without_one_come_in_the_criteria_s_order() -> None:
    two = Criterion(
        number=4,
        text="both",
        tests=(
            CriterionTest(command="sh a.sh", files=("a.sh",)),
            CriterionTest(command="sh b.sh", files=("b.sh", "c.sh")),
        ),
    )
    tests = checks_red.tests_of((TESTED, REASONED, two))
    assert [(test.criterion, test.command, test.files) for test in tests] == [
        (1, "sh tests/login.sh", ("tests/login.sh",)),
        (4, "sh a.sh", ("a.sh",)),
        (4, "sh b.sh", ("b.sh", "c.sh")),
    ]
    assert all(test.on_branch is None and test.problem is None for test in tests)
    assert checks_red.without_of((TESTED, REASONED, two)) == (
        WithoutTest(criterion=3, why="no test can see a color"),
    )


def test_a_criterion_with_neither_a_test_nor_a_reason_is_refused() -> None:
    refusal = checks_red.precondition(
        (TESTED, UNTESTED), "", FOUND, "origin/main", fast=False
    )
    assert refusal is not None
    assert refusal.code == "criteria"
    assert refusal.why == (
        "criterion 2 names no test: every criterion is held by a test at the end of a build"
    )
    assert refusal.fix == (
        "add `- test: `COMMAND` in `FILE`` under it in the plan, or `- no test: "
        "REASON` when no test can hold it"
    )
    fast = checks_red.precondition((UNTESTED,), "", FOUND, "origin/main", fast=True)
    assert fast is not None
    assert fast.fix == (
        "add `- test: `COMMAND` in `FILE`` under it in the criteria.md of the task on the "
        "fast track, or `- no test: REASON` when no test can hold it"
    )


def test_changes_nobody_committed_are_refused() -> None:
    refusal = checks_red.precondition(
        (TESTED,), " M a.py", FOUND, "origin/main", fast=False
    )
    assert refusal is not None
    assert refusal.why == "the worktree has changes nobody committed:\n M a.py"
    assert refusal.code == "criteria"
    assert refusal.fix == (
        "commit them or remove them: this check runs what the branch holds, and they are not in it"
    )


def test_a_branch_with_no_commit_beyond_the_base_is_refused() -> None:
    same = Inputs(tip=TIP, base=TIP)
    refusal = checks_red.precondition((TESTED,), "", same, "origin/main", fast=False)
    assert refusal is not None
    assert refusal.code == "criteria"
    assert refusal.why == (
        "the branch has no commit beyond origin/main, so there is no change for a test to hold"
    )
    assert refusal.fix == "commit the change on the branch, then run the check again"


def test_a_run_that_may_start_is_not_refused() -> None:
    assert (
        checks_red.precondition((TESTED, REASONED), "", FOUND, "main", fast=False)
        is None
    )


def test_a_run_that_did_not_hold_is_refused_in_the_words_of_its_first_problem() -> None:
    held = RedTest(criterion=1, command="sh a.sh", on_branch=0, on_base=1)
    wrong = RedTest(
        criterion=2, command="sh b.sh", on_branch=0, on_base=0, problem="passes there"
    )
    later = RedTest(
        criterion=3, command="sh c.sh", on_branch=1, on_base=1, problem="later"
    )
    bad = Red(ok=False, at=MOMENT, digest="d", inputs=FOUND, tests=(held, wrong, later))
    refusal = checks_red.failed(bad)
    assert refusal is not None
    assert refusal.code == "criteria"
    assert refusal.why == "criterion 2: `sh b.sh` passes there"
    assert refusal.fix == (
        "a builder repairs the test or the plan, and runs the check again; the check is "
        "never edited to pass"
    )
    good = Red(ok=True, at=MOMENT, digest="d", inputs=FOUND, tests=(held,))
    assert checks_red.failed(good) is None


# The branch of criteria-wait-line-says-it-waits (2026-11-30), and its test line.
QUEUE_TEST = "tests/unit/task/test_queue.py"
FIRST_STEPS = "src/lem/model/task/first_steps.py"
WAIT_LINE = frozenset((QUEUE_TEST, FIRST_STEPS))
# What criterion 2 names, of which the branch changed all but the last.
HELPERS = (
    QUEUE_TEST,
    "tests/fixtures/orders.json",
    "pkg/order_test.go",
    "testdata/orders.json",
)
HELPERS_CHANGED = WAIT_LINE | set(HELPERS[:3])
GENERAL_FIX = "and name only test files and test helpers there"
INLINE_FIX = "move it into a test file, since the file laid over the base commit"
SCRIPT_FIX = "is the test itself, move it to a test's path"


def line_of(*files: str, number: int = 1) -> Criterion:
    """A criterion whose one test line names `files`."""
    test = CriterionTest(command=f"uv run pytest {QUEUE_TEST}", files=files)
    return Criterion(number=number, text="the wait line says it waits", tests=(test,))


def test_a_test_line_that_names_a_changed_source_file_is_refused() -> None:
    refusal = checks_red.only_tests(
        (TESTED, line_of(QUEUE_TEST, FIRST_STEPS, number=2)), WAIT_LINE
    )
    assert refusal is not None
    assert refusal.code == "criteria"
    assert refusal.why == (
        f"criterion 2: its test line names {FIRST_STEPS}, a file the branch changed whose "
        "path is not a test's: laid over the base commit, it carries the change there, and "
        "the test passes on the base too"
    )
    assert refusal.fix == (
        f"remove {FIRST_STEPS} from the test line of criterion 2, "
        f"and name only test files and test helpers there; when {FIRST_STEPS} is the test "
        "itself, move it to a test's path and name it there"
    )
    assert checks_red.only_tests((TESTED, line_of(QUEUE_TEST)), WAIT_LINE) is None


@pytest.mark.parametrize(
    "written",
    [f"./{FIRST_STEPS}", f"./tests/../{FIRST_STEPS}", f"tests/../{FIRST_STEPS}"],
)
def test_a_changed_source_file_is_refused_in_each_spelling_git_reads_as_it(
    written: str,
) -> None:
    refusal = checks_red.only_tests((line_of(QUEUE_TEST, written),), WAIT_LINE)
    assert refusal is not None
    assert f"its test line names {written}, a file the branch changed" in refusal.why
    assert refusal.fix.startswith(f"remove {written} from the test line of criterion 1")


def test_a_new_script_named_on_its_line_is_told_to_move_to_a_test_path() -> None:
    script = CriterionTest(command="sh check.sh", files=("check.sh",))
    criterion = Criterion(number=1, text="the word is there", tests=(script,))
    refusal = checks_red.only_tests((criterion,), frozenset(("check.sh",)))
    assert refusal is not None
    assert refusal.fix.endswith(
        "; when check.sh is the test itself, move it to a test's path and name it there"
    )


@pytest.mark.parametrize("named", HELPERS)
def test_a_named_test_file_or_a_file_the_branch_did_not_change_goes_through(
    named: str,
) -> None:
    assert checks_red.only_tests((line_of(named),), HELPERS_CHANGED) is None


def test_a_line_of_test_files_and_an_unchanged_helper_goes_through() -> None:
    assert checks_red.only_tests((line_of(*HELPERS),), HELPERS_CHANGED) is None


def test_a_changed_rust_file_is_refused_with_where_its_test_goes() -> None:
    changed = frozenset(("src/lib.rs", "tests/export.rs"))
    inline = checks_red.only_tests((line_of("src/lib.rs"),), changed)
    assert inline is not None
    assert "its test line names src/lib.rs, a file the branch changed" in inline.why
    assert inline.fix == (
        f"remove src/lib.rs from the test line of criterion 1, {GENERAL_FIX}; when the "
        f"test is in src/lib.rs, {INLINE_FIX} carries the change"
    )
    beside = checks_red.only_tests((line_of("tests/export.rs", "src/lib.rs"),), changed)
    assert beside is not None
    assert beside.fix.startswith(
        f"remove src/lib.rs from the test line of criterion 1, {GENERAL_FIX}"
    )
    assert checks_red.only_tests((line_of("tests/export.rs"),), changed) is None
    plain = checks_red.only_tests((line_of(FIRST_STEPS),), WAIT_LINE)
    assert plain is not None
    assert INLINE_FIX not in plain.fix
    assert SCRIPT_FIX not in inline.fix
