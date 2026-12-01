"""The checks take the criteria file into the record before their first command, on a real
repository (the plan 2026-11-30-fast-track-checks-read-criteria-file): a test line a repair
builder changed is the one the whole run uses, with no `lem criteria record` by anyone, and a
criterion reworded with no record of the change is refused before any command runs.

The task is the skeleton's fast-track task taken to the step `checks`
(`tests/journeys/landing/test_checks.py`), and for the standard track the same task with its
criteria in a plan its record names.
"""

from typing import TYPE_CHECKING

import pytest

from journeys.landing.test_checks import (
    PLAN,
    checks,
    committed,
    criteria_tests,
    polish,
    recorded_tests,
    settings,
    standard,
)
from journeys.test_skeleton import SLUG, World, lem, made, upto
from lem.app.landing import checks_gate, checks_red_places, checks_run
from lem.records.criterion import CriterionTest
from lem.records.journal.landing import CheckEnd
from lem.records.journal.task import CriteriaNoted
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from lem.app.landing import frame
    from lem.records.criterion import Criterion
    from lem.records.landing.checks import Outcome
    from lem.records.red import RedTest

# The criterion's test: it fails on the base, whose README says recieve, and passes on the tip.
TEST = "sh tests/receive.sh"
SCRIPT = "grep -q receive README.md\n"
# The file the test line named first, which the red check would lay over the base, so that the
# test passes there too; the repair builder's line names the test's own file.
WRONG = CriterionTest(command=TEST, files=("README.md",))
RIGHT = CriterionTest(command=TEST, files=("tests/receive.sh",))


@pytest.fixture
def world(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> World:
    """The skeleton's task, up to the step `checks`, with the criterion's test committed."""
    made_world = made(tmp_path, monkeypatch)
    upto(capsys, made_world, "checks")
    committed(made_world, "tests/receive.sh", SCRIPT, "test: receive")
    return made_world


def recorded(world: World) -> tuple[Criterion, ...]:
    """The criteria in the task's record now."""
    return tasks.read(world.checkout / ".lem" / "state", SLUG).task.criteria.criteria


def recorded_lines(world: World) -> int:
    """How many Activity lines say the criteria were recorded."""
    journal = tasks.read(world.checkout / ".lem" / "state", SLUG).journal
    return sum(
        1
        for entry in journal
        if isinstance(entry, CriteriaNoted) and entry.event == "recorded"
    )


def watched(
    monkeypatch: pytest.MonkeyPatch, world: World
) -> tuple[list[tuple[str, ...]], list[tuple[str, ...]]]:
    """The files of the criterion's tests on record when the first command runs, and the files
    the red check lays over the base, as each run gives them."""
    at_first: list[tuple[str, ...]] = []
    laid_files: list[tuple[str, ...]] = []
    every, laid = checks_run.every, checks_red_places.laid

    def first(context: frame.Context) -> tuple[Outcome, ...]:
        at_first.append(recorded(world)[0].tests[0].files)
        return every(context)

    def lays(worktree: Path, tip: str, tests: Sequence[RedTest]) -> tuple[str, ...]:
        found = laid(worktree, tip, tests)
        laid_files.append(found)
        return found

    monkeypatch.setattr(checks_run, "every", first)
    monkeypatch.setattr(checks_red_places, "laid", lays)
    return at_first, laid_files


def test_a_test_line_the_repair_changed_in_criteria_md_is_the_one_the_run_uses(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # `lem criteria record` refuses WRONG, a file the branch changed that is no test, so the
    # case puts the line straight into the record, as a record written before that rule holds it.
    criteria_tests(world, WRONG)
    took = lem(capsys, world.worktree, "criteria", "record", SLUG)
    assert (took["ok"], took["refusal"]["code"]) == (False, "criteria"), took
    recorded_tests(world, WRONG)
    assert recorded(world)[0].tests == (WRONG,)
    lines = recorded_lines(world)
    criteria_tests(world, RIGHT)
    at_first, laid_files = watched(monkeypatch, world)
    checked = checks(capsys, world)
    assert checked["ok"] is True, checked
    assert at_first == [("tests/receive.sh",)]
    assert laid_files == [("tests/receive.sh",)]
    assert recorded(world)[0].tests == (RIGHT,)
    assert recorded_lines(world) == lines + 1
    record = world.record()
    assert (
        record["landing"]["checked"]["criteria_digest"]
        == (record["task"]["criteria"]["digest"])
    )
    settings(world, '["test -f README.md"]')
    assert checks(capsys, world)["ok"] is True
    assert recorded_lines(world) == lines + 1


def test_a_test_line_the_lead_committed_in_the_plan_reaches_polish_and_the_checks(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    standard(world, f"   - test: `{TEST}` in `README.md`\n")
    plan = (world.worktree / PLAN).read_text()
    committed(
        world,
        PLAN,
        plan.replace("in `README.md`", "in `tests/receive.sh`"),
        "docs: the test line of criterion 1",
    )
    brief = polish(capsys, world)
    assert brief["ok"] is True, brief
    assert brief["result"]["frozen"] == ["tests/receive.sh", PLAN]
    assert recorded(world)[0].tests == (RIGHT,)
    done = polish(capsys, world, "--done")
    assert done["ok"] is True, done
    checked = checks(capsys, world)
    assert checked["ok"] is True, checked
    assert recorded(world)[0].tests == (RIGHT,)


SAID = "1. The README says receive, not recieve.\n"
REWORDED = "1. The README says receive, not recieve, in its first line.\n"


def reworded(capsys: pytest.CaptureFixture[str], world: World, track: str) -> None:
    """Criterion 1 in other words, with no record of the change: in `criteria.md` on the fast
    track; on the standard track in a commit of the plan after the polish pass."""
    if track == "fast":
        criteria_tests(world, RIGHT)
        took = lem(capsys, world.worktree, "criteria", "record", SLUG)
        assert took["ok"] is True, took
        sheet = world.task_folder / "criteria.md"
        sheet.write_text(sheet.read_text().replace(SAID, REWORDED))
        return
    standard(world, f"   - test: `{TEST}` in `tests/receive.sh`\n")
    assert polish(capsys, world)["ok"] is True
    done = polish(capsys, world, "--done")
    assert done["ok"] is True, done
    plan = (world.worktree / PLAN).read_text()
    committed(world, PLAN, plan.replace(SAID, REWORDED), "docs: criterion 1, reworded")


@pytest.mark.parametrize("track", ["fast", "standard"])
def test_a_criterion_reworded_with_no_record_is_refused_before_the_first_command(
    world: World,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    track: str,
) -> None:
    marker = world.folder / "ran"
    settings(world, f'["touch {marker}"]')
    reworded(capsys, world, track)
    before = recorded(world)
    gate: list[object] = []
    monkeypatch.setattr(checks_gate.Gate, "passed", gate.append)
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "criteria-differ"
    assert "criterion 1 of" in refused["why"]
    assert (gate, marker.exists()) == ([], False)
    assert recorded(world) == before
    record = tasks.read(world.checkout / ".lem" / "state", SLUG)
    assert record.landing is not None
    assert record.landing.checked is not None
    assert record.landing.checked.outcome == "refused"
    end = record.journal[-1]
    assert isinstance(end, CheckEnd)
    assert end.outcome == "refused"


def test_a_criterion_reworded_in_the_plan_is_refused_at_the_start_of_the_polish_pass(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    standard(world, f"   - test: `{TEST}` in `tests/receive.sh`\n")
    before = recorded(world)
    plan = (world.worktree / PLAN).read_text()
    committed(world, PLAN, plan.replace(SAID, REWORDED), "docs: criterion 1, reworded")
    assert polish(capsys, world)["refusal"]["code"] == "criteria-differ"
    assert "polished" not in world.record()["landing"]
    assert recorded(world) == before
