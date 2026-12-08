"""The run of the criteria's tests keeps what each test printed on the branch (`branch_output`,
`records/red.py`), and a run of the release before, which kept none, is not reused
(`checks_judge.taken`, `checks.holds`): the landing's checks run the tests again, so that the
review always reads a branch output. The records of the release before are read, and the
release before reads the new ones."""

from typing import TYPE_CHECKING
from unittest.mock import Mock

import msgspec
from msgspec.structs import replace

from lem.app.landing import checks_criteria, checks_judge, checks_plan, frame
from lem.model.landing import checks
from lem.model.landing.world import Due, Held
from lem.records.base import Frozen, TaskPath
from lem.records.red import Inputs, Red, RedTest
from unit.landing.worlds import BASE, MOMENT, PREPARED, TIP, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.records.record import Record

# Criterion 2's first test as a run of the release before kept it (Lem 0.4.26): the file of its
# words on the base, and none of the branch.
OLD = RedTest(
    criterion=2,
    command="sh tests/check.sh",
    files=("tests/check.sh",),
    on_branch=0,
    on_base=1,
    base_output="red/criterion-2.1-base.log",
)
NEW = replace(OLD, branch_output="red/criterion-2.1-branch.log")
INPUTS = Inputs(tip=TIP, base=BASE)


def ran(*tests: RedTest) -> Red:
    """A run of the criteria's tests that passed at the tip, with `tests`."""
    return Red(ok=True, at=MOMENT, digest="d", inputs=INPUTS, tests=tests)


def with_red(made: Record, red: Red) -> Record:
    """The record `made` with `red` as its run of the criteria's tests."""
    criteria = replace(made.task.criteria, red=red)
    return replace(made, task=replace(made.task, criteria=criteria))


class OldRedTest(Frozen, frozen=True, kw_only=True):
    """`RedTest` as the release before reads it: no `branch_output`."""

    criterion: int
    command: str
    files: tuple[str, ...] = ()
    on_branch: int | None = None
    on_base: int | None = None
    problem: str | None = None
    base_output: TaskPath | None = None


def test_a_run_of_the_release_before_is_read_and_the_new_keeps_each_old_key() -> None:
    old = {
        "criterion": 2,
        "command": "sh tests/check.sh",
        "files": ["tests/check.sh"],
        "on_branch": 0,
        "on_base": 1,
        "base_output": "red/criterion-2.1-base.log",
    }
    assert msgspec.json.decode(msgspec.json.encode(old), type=RedTest) == OLD
    written = msgspec.json.decode(msgspec.json.encode(NEW))
    assert {key: written[key] for key in old} == old
    assert written["branch_output"] == "red/criterion-2.1-branch.log"
    record = msgspec.json.decode(msgspec.json.encode(ran(NEW)))
    assert record["tests"] == [written]


def test_the_release_before_reads_a_run_the_new_code_writes() -> None:
    read = msgspec.json.decode(msgspec.json.encode(NEW), type=OldRedTest)
    assert msgspec.structs.asdict(read) == {
        key: value
        for key, value in msgspec.structs.asdict(NEW).items()
        if key != "branch_output"
    }


def test_the_checks_do_not_take_a_passed_run_that_kept_no_branch_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # the same tip, criteria and inputs: only the run's form tells the two apart
    monkeypatch.setattr(checks_criteria, "inputs", lambda *_: INPUTS)
    monkeypatch.setattr(checks_plan, "can_take", lambda *_: True)
    where = workspace(tmp_path / "checkout")

    def taken(red: Red) -> str | None:
        context = frame.Context(
            ports=Mock(), workspace=where, record=with_red(task(), red), world=world()
        )
        return checks_judge.taken(context)

    assert taken(ran(NEW)) == TIP
    assert taken(ran(OLD)) is None
    assert taken(ran(NEW, OLD)) is None


def test_passed_checks_beside_a_run_that_kept_no_branch_output_are_due_again() -> None:
    passed = task(**PREPARED)
    assert checks.holds(with_red(passed, ran(NEW)), world()) == Held(
        why="the checks passed on this tip"
    )
    assert checks.holds(with_red(passed, ran(OLD)), world()) == Due(
        step="checks",
        why="the run of the criteria's tests on record keeps no branch output: a run of "
        "the release before",
    )
    # a run with no test keeps no output of either side, and is no run of the release before
    assert isinstance(checks.holds(with_red(passed, ran()), world()), Held)
