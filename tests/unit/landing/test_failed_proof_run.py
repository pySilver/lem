"""A failed run of the criteria's tests on the tip the checks passed on undoes those checks
(criterion 3 of `docs/plans/2026-12-11-small-landing-defects-from-the-suite-designs.md`, task
2): `checks.holds` gives the checks due again, in the words of the run's check, which name the
criterion and its test, and an open pull request gets a new round at once."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import begin_cause, checks, phases, review
from lem.model.landing.world import Due, Held
from lem.records.red import Failed, Inputs, Red, RedTest
from unit.landing.worlds import (
    BASE,
    MOMENT,
    OPENED,
    PREPARED,
    PROPOSED,
    TIP,
    task,
    world,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.records.record import Record

# The tip `abc123` of the criterion's story is `TIP` here, and `ITEMS` the commit that only
# adds the review's items after it. A run fails an hour after the review and the proposal, and
# the landing looks again an hour after that.
ITEMS = "2" * 40
FAILED = MOMENT + timedelta(hours=1)
AFTER = MOMENT + timedelta(hours=2)
FIRST = RedTest(
    criterion=1,
    command="sh tests/word.sh",
    files=("tests/word.sh",),
    on_branch=0,
    on_base=1,
    branch_output="red/1-branch.txt",
)
SECOND = RedTest(
    criterion=2,
    command="sh tests/line.sh",
    files=("tests/line.sh",),
    on_branch=0,
    on_base=1,
    branch_output="red/2-branch.txt",
)
FAILS = (
    "fails in a fresh worktree of the branch (exit 1; what it printed is in "
    "red/2-branch.txt). If it passes in the task's worktree, it needs something a fresh one "
    "lacks: put the commands that make it into checks.setup of .lem/settings.toml"
)


def run(*, ok: bool, tip: str = TIP) -> Red:
    """A run of the two tests on `tip`: both hold, or criterion 2's fails on the branch."""
    second = SECOND if ok else replace(SECOND, on_branch=1, problem=FAILS)
    return Red(
        ok=ok,
        at=MOMENT,
        digest="d",
        inputs=Inputs(tip=tip, base=BASE),
        tests=(FIRST, second),
    )


def with_run(fields: Mapping[str, object], red: Red) -> Record:
    """A task at the landing's `fields`, with `red` as the run of its criteria on record."""
    made = task("landing", **fields)
    criteria = replace(made.task.criteria, red=red)
    return replace(made, task=replace(made.task, criteria=criteria))


def test_a_failed_run_on_the_checked_tip_makes_the_checks_due_and_names_criterion_2() -> (
    None
):
    passed = with_run(PREPARED, run(ok=True))
    assert checks.holds(passed, world()) == Held(why="the checks passed on this tip")
    failed = checks.holds(with_run(PREPARED, run(ok=False)), world())
    assert failed == Due(step="checks", why=f"criterion 2: `sh tests/line.sh` {FAILS}")


def test_a_failed_run_of_another_tip_leaves_the_checks_of_this_one() -> None:
    other = with_run(PREPARED, run(ok=False, tip="a" * 40))
    assert checks.holds(other, world()) == Held(why="the checks passed on this tip")


def test_an_open_pull_request_gets_a_new_round_when_a_run_fails_on_its_tip() -> None:
    held = phases.due(with_run(OPENED, run(ok=True)), world())
    assert held.step != "start"
    found = phases.due(with_run(OPENED, run(ok=False)), world())
    assert found == Due(
        step="start",
        why=f"criterion 2: `sh tests/line.sh` {FAILS}: a new round",
    )


def test_a_failed_run_on_a_tip_that_only_adds_items_makes_the_checks_due() -> None:
    """The review's items, committed by Lem after the checked tip, make the tip `ITEMS`: the
    passed checks of `TIP` cover it, so a run on it that fails undoes them too."""
    filed = world(tip=ITEMS, item_chain=(TIP, ITEMS))
    held = checks.holds(with_run(PREPARED, run(ok=True, tip=ITEMS)), filed)
    assert held == Held(why="the checks passed on this tip")
    failed = checks.holds(with_run(PREPARED, run(ok=False, tip=ITEMS)), filed)
    assert failed == Due(step="checks", why=f"criterion 2: `sh tests/line.sh` {FAILS}")


def test_an_open_pull_request_gets_a_new_round_for_the_short_read_of_a_later_run() -> (
    None
):
    """Criterion 3, step 4, on an open pull request: a run failed on its tip after the proposal,
    and a later run passed before any step of the landing ran. Only a round gives the short
    read of what the later run printed, so a new round is due, and its line says why; once a
    round proposed the tip after the failure, no other is."""
    later = with_failure(with_run(OPENED, run(ok=True)))
    found = phases.due(later, world(now=AFTER))
    assert found == Due(step="start", why=f"{review.LATER_RUN}: a new round")
    landing = later.landing
    assert landing is not None
    line = begin_cause.cause_of(later, landing, world(now=AFTER))
    assert line == review.LATER_RUN
    proposed = replace(PROPOSED, at=AFTER)
    again = with_failure(with_run({**OPENED, "proposed": proposed}, run(ok=True)))
    assert phases.due(again, world(now=AFTER)).step != "start"
    round_two = with_failure(with_run(PREPARED, run(ok=True)))
    assert phases.due(round_two, world(now=AFTER)) == Due(
        step="read", why=review.LATER_RUN
    )


def with_failure(record: Record) -> Record:
    """The record with a run on `TIP` that failed after its review, as the newest failure."""
    criteria = replace(record.task.criteria, failed=Failed(tip=TIP, at=FAILED))
    return replace(record, task=replace(record.task, criteria=criteria))
