"""A check that judged another tree or had red commands gives the owner its exact repair."""

from pathlib import Path

from lem.model.landing import checks_ended
from lem.records.landing.checks import Outcome
from unit.landing.worlds import OTHER, TIP


def test_a_tracked_edit_names_the_changes_and_how_to_put_them_back() -> None:
    refused = checks_ended.tree_moved("fix-login", "/work/fix-login", " M login.py")
    assert (refused.code, refused.why, refused.fix) == (
        "tracked-change",
        (
            "a command of the checks changed what git tracks, so its result is about another "
            "tree:\n M login.py"
        ),
        (
            "put the files back (`git -C /work/fix-login checkout -- FILE`) and make the command "
            "change no tracked file, then run `lem land checks fix-login` again"
        ),
    )


def test_a_commit_names_both_heads_and_the_command_to_restore_the_start() -> None:
    refused = checks_ended.committed("fix-login", "/work/fix-login", TIP, OTHER)
    assert (refused.code, refused.why, refused.fix) == (
        "tracked-change",
        (
            "a command of the checks made a commit on the branch (111111111..999999999), "
            "so its result is about another tree"
        ),
        (
            f"make the command commit nothing, put the branch back with `git -C /work/fix-login "
            f"reset --hard {TIP}`, then run `lem land checks fix-login` again"
        ),
    )


FOLDER = Path("/state/tasks/fix-login")
# Criterion 3 of the plan 2026-11-28-full-run-guard-ignores-other-tasks: the totals on standard
# output, then the red line on standard error, and exit 1.
FULL = Outcome(
    command="tests --level full",
    exit=1,
    last="FAIL the run left a lock behind",
    output="checks/r1-1-f187cff1ecaa.log",
    passed=False,
)
SILENT = Outcome(
    command="make check", exit=2, last="", output="checks/r1-2-0a1b2c.log", passed=False
)


def test_red_checks_name_each_failed_command_in_run_order_with_its_last_line_and_output() -> (
    None
):
    refused = checks_ended.red((FULL, SILENT), FOLDER)
    assert (refused.code, refused.why, refused.fix) == (
        "red",
        (
            "the checks are red on 2 command(s): tests --level full, whose last line is "
            '"FAIL the run left a lock behind" (its output: '
            "/state/tasks/fix-login/checks/r1-1-f187cff1ecaa.log); make check, which printed "
            "nothing (its output: /state/tasks/fix-login/checks/r1-2-0a1b2c.log)"
        ),
        (
            "a builder reads the output files and repairs the change; the checks are never "
            "edited to pass"
        ),
    )
