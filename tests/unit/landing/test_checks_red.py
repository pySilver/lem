"""The rules of the check that each criterion's tests pass on the branch and fail on the base
(`model/landing/checks_red.py`): which test runs under the serial lock, the files laid over the
base that carry the branch's change there, what went wrong with a test from its two exits, and
the refusals of a run that may not start or did not hold."""

from datetime import UTC, datetime
from pathlib import Path

import pytest

from lem.app.landing import checks_red_run
from lem.kernel import errors
from lem.model.landing import checks_red
from lem.records.criterion import Criterion, CriterionTest
from lem.records.red import Inputs, Red, RedTest, SetupRun, WithoutTest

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
    ("green", "red", "start"),
    [
        (0, 1, None),
        (0, 2, None),
        (1, 1, "fails in a fresh worktree of the branch (exit 1)."),
        (0, 0, "passes on the base commit too, so it does not test the change"),
        (0, 127, "does not start on the base commit (exit 127), so"),
        (0, 126, "does not start on the base commit (exit 126), so"),
    ],
)
def test_a_test_holds_when_it_passes_on_the_branch_and_fails_where_it_started_on_the_base(
    green: int, red: int, start: str | None
) -> None:
    problem = checks_red.problem_of(green, red)
    if start is None:
        assert problem is None
    else:
        assert problem is not None
        assert problem.startswith(start)


def test_a_test_that_fails_on_the_branch_names_checks_setup() -> None:
    problem = checks_red.problem_of(1, 1)
    assert problem is not None
    assert problem == (
        "fails in a fresh worktree of the branch (exit 1). If it passes in the "
        "task's worktree, it needs something a fresh one lacks: put the commands that "
        "make it into checks.setup of .lem/settings.toml"
    )
    kept = checks_red.problem_of(1, 1, (), "/state/tasks/a/red/criterion-1.1-abc.log")
    assert kept is not None
    assert kept.startswith(
        "fails in a fresh worktree of the branch (exit 1; what it printed is in "
        "/state/tasks/a/red/criterion-1.1-abc.log). If it passes"
    )
    assert checks_red.problem_of(0, 1, (), "/state/tasks/a/red/x.log") is None


def test_a_test_that_does_not_start_on_the_base_is_told_what_to_name_with_no_language() -> (
    None
):
    # 126 and 127 are the shell's own exits, whatever program the command starts; any other
    # exit on the base is a failure, which the review judges by the words kept of it.
    assert checks_red.problem_of(0, 127) == (
        "does not start on the base commit (exit 127), so its failure there proves "
        "nothing. If what the base lacks is a file of the test, name it on the test line; "
        "if what is absent is the change itself, make the test fail on it and not stop "
        "before it"
    )
    assert checks_red.problem_of(0, 2, ("tests/a.sh",)) is None


# The branch of criteria-wait-line-says-it-waits (2026-11-30): a source file and its test.
QUEUE_TEST = "tests/unit/task/test_queue.py"
FIRST_STEPS = "src/lem/model/task/first_steps.py"


def test_a_test_that_passes_on_the_base_too_names_the_files_that_carried_the_change() -> (
    None
):
    # criteria-wait-line-says-it-waits, 2026-11-30: the line named the changed source file
    # beside the test; the refusal names both, with no pattern of a test's path.
    problem = checks_red.problem_of(0, 0, (FIRST_STEPS, QUEUE_TEST))
    assert problem == (
        "passes on the base commit too, so it does not test the change. The branch changed "
        "these files of the test lines, and they were laid over the base commit: "
        f"{FIRST_STEPS}, {QUEUE_TEST}. A file among them that carries the change and not the "
        "test comes off its line; a test that lives in a file with the change goes into a "
        "file of its own, or the criterion says `- no test: REASON`"
    )
    # no file laid over the base was changed: the words name none
    assert checks_red.problem_of(0, 0) == (
        "passes on the base commit too, so it does not test the change"
    )


def test_the_overlay_s_changed_files_are_each_named_once_in_git_s_form() -> None:
    # two lines write one file in two ways: the refusal names it once, as git does
    changed = frozenset((QUEUE_TEST, FIRST_STEPS, "src/lib.rs"))
    laid = (
        QUEUE_TEST,
        f"./{FIRST_STEPS}",
        f"tests/../{FIRST_STEPS}",
        "fixtures/orders.json",
        "src/lib.rs",
        QUEUE_TEST,
    )
    assert checks_red.overlaid(laid, changed) == (
        FIRST_STEPS,
        "src/lib.rs",
        QUEUE_TEST,
    )
    assert checks_red.overlaid(("fixtures/orders.json",), changed) == ()


def test_a_file_the_run_laid_in_another_spelling_is_not_among_those_the_base_lacked() -> (
    None
):
    tests = (RedTest(criterion=1, command="sh t.sh", files=(f"./{FIRST_STEPS}",)),)
    run = checks_red_run.Run(
        checkout=Path("/c"),
        folder=Path("/f"),
        found=FOUND,
        tests=tests,
        without=(),
        digest="d",
        laid=(f"./{FIRST_STEPS}",),
        changed=(FIRST_STEPS, QUEUE_TEST, "src/other.py"),
        kept=(Path("/f/red/k.log"),),
    )
    red = run.red(MOMENT, tests, ())
    assert red.run_without == ("src/other.py", QUEUE_TEST)
    # the record keeps the line as it is written
    assert red.tests[0].files == (f"./{FIRST_STEPS}",)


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


@pytest.mark.parametrize(
    ("side", "fresh"),
    [
        (checks_red_run.BRANCH, "a fresh worktree of the branch"),
        (
            checks_red_run.BASE,
            "a fresh worktree of the base commit, with the test files laid over it",
        ),
    ],
)
def test_a_failed_checks_setup_keeps_what_it_printed_in_a_file_its_refusal_names(
    tmp_path: Path, side: str, fresh: str
) -> None:
    failing = "echo the lock file is stale; echo the trace >&2; exit 3"
    found = Inputs(tip=TIP, base=BASE, setup=("true", failing, "echo never"))
    folder = tmp_path / "task"
    place = tmp_path / "place"
    place.mkdir()
    run = checks_red_run.Run(
        checkout=tmp_path,
        folder=folder,
        found=found,
        tests=(),
        without=(),
        digest="d",
        laid=(),
        changed=(),
        kept=(),
    )
    setups: list[SetupRun] = []
    with pytest.raises(errors.Refusal) as refused:
        run.setup(side, place, setups)
    kept = folder / "red" / f"setup-{side}.log"
    assert refused.value.code == "criteria"
    assert refused.value.why == (
        f"`{failing}` of checks.setup failed in {fresh} (exit 3; what it printed is in "
        f"{kept}), so no test could run there"
    )
    assert refused.value.fix == "correct that command in .lem/settings.toml"
    assert kept.read_text() == "the lock file is stale\nthe trace\n"
    # the command that succeeded keeps nothing, and the one after the failure never ran
    assert [(one.command, one.exit) for one in setups] == [("true", 0), (failing, 3)]
    assert [one.name for one in (folder / "red").iterdir()] == [kept.name]
