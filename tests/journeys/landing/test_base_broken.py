"""A criterion's test that the base broke, on a real repository
(`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 2, criteria 1, 3, 4, 5,
6 and 7): the skeleton's task on the standard track, whose criterion's test `tests/receive.sh`
fails once the base holds a file `BROKEN`. A base commit that adds it before the polish pass is
named at `lem land polish --done`; one that comes after the pass is named in the checks; the
repair of the named test passes, and what Lem did not name stays frozen.

The helpers are those of `test_checks.py` (decision 14 of the task's record: two open tasks
change that file over most of its lines). Each case drives one path; the rules under it are
unit cases of `tests/unit/landing/test_base_broke_*.py`.
"""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.repo import run_git
from journeys.landing.test_checks import (
    PLAN,
    checks,
    committed,
    due,
    polish,
    record_of,
    standard,
)
from journeys.test_skeleton import SLUG, lem, made, upto
from lem.model.criteria import digest
from lem.model.landing import polish as polish_rules
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from journeys.landing.test_checks import Envelope
    from journeys.test_skeleton import World
    from lem.records.record import Record

SHORT = 9
RECEIVE = "tests/receive.sh"
RECEIVE_LINE = f"   - test: `sh {RECEIVE}` in `{RECEIVE}`\n"
# The test as the task wrote it: it fails once the base holds `BROKEN`, and on the base, whose
# README still says recieve.
TEST = "test ! -f BROKEN && grep -q receive README.md\n"
# The test as the repair builder leaves it: it tests the criterion again on the new base.
REPAIRED = "grep -q receive README.md\n"
LINE = "tests/line.sh"
SECOND = f"2. The README says it in one line.\n   - test: `sh {LINE}` in `{LINE}`\n"


@pytest.fixture
def world(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> World:
    """The skeleton's task, up to the step `checks`, as `test_checks.py` makes it."""
    made_world = made(tmp_path, monkeypatch)
    upto(capsys, made_world, "checks")
    return made_world


def with_test(world: World, tests: str = RECEIVE_LINE) -> None:
    """The task on the standard track with the test of its criterion committed."""
    committed(world, RECEIVE, TEST, "test: receive")
    standard(world, tests)


def approved_as_planned(world: World) -> None:
    """The owner's last approval holds each criterion of the plan, as his approval of a plan
    with two criteria on the standard track does."""

    def both(found: Record) -> Record:
        criteria = found.task.criteria
        planned = criteria.criteria
        last = replace(
            criteria.approvals[-1],
            criteria=planned,
            digest=digest.of_texts("full", planned),
        )
        approvals = (*criteria.approvals[:-1], last)
        task = replace(found.task, criteria=replace(criteria, approvals=approvals))
        return replace(found, task=task)

    state = world.checkout / ".lem" / "state"
    tasks.update(state, SLUG, both, tasks.read(state, SLUG).revision)


def base_breaks(world: World) -> None:
    """A commit of another task on origin's base that breaks the test of criterion 1."""
    world.repo.outside_commit("main", {"BROKEN": b"another task's file\n"})


def named_at_done(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """The base breaks the test before the polish pass starts, `lem land base` takes it, and
    the pass makes one commit: the refusal of its `--done`, with the pass's start."""
    base_breaks(world)
    based = lem(capsys, world.checkout, "land", "base", SLUG)
    assert based["ok"] is True, based
    start = polish(capsys, world)
    assert start["ok"] is True, start
    committed(world, "NOTES.md", "a note the pass corrected\n", "docs: a note")
    return {**polish(capsys, world, "--done"), "before": start["result"]["before"]}


def test_criterion_1_a_test_the_base_broke_before_the_pass_is_named_at_done(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    with_test(world)
    done = named_at_done(capsys, world)
    before = done["before"]
    note = run_git(world.worktree, "rev-parse", "HEAD")
    refused = done["refusal"]
    assert refused["code"] == "base-broke", refused
    assert before[:SHORT] in refused["why"]
    assert note[:SHORT] not in refused["why"] + refused["fix"]
    landing = record_of(world)["landing"]
    (entry,) = landing["base_broken"]
    assert (entry["criterion"], entry["command"]) == (1, f"sh {RECEIVE}")
    assert (entry["reference"], entry["tip"]) == (before, note)
    assert entry["base"][:SHORT] in refused["why"]
    assert "after" not in landing["polished"]
    assert record_of(world)["task"]["criteria"]["red"]["inputs"]["tip"] == note
    assert due(capsys, world) == "polish"


def test_criterion_3_the_repair_of_the_named_test_passes_done_and_the_checks(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    with_test(world)
    named_at_done(capsys, world)
    committed(world, RECEIVE, REPAIRED, "test: receive on the new base")
    done = polish(capsys, world, "--done")
    assert done["ok"] is True, done
    assert "after" in record_of(world)["landing"]["polished"]
    assert due(capsys, world) == "checks"
    checked = checks(capsys, world)
    assert checked["ok"] is True, checked


def test_criterion_4_a_pass_that_edits_a_test_lem_did_not_name_is_frozen(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    committed(world, LINE, "grep -q 'says receive' README.md\n", "test: one line")
    with_test(world, RECEIVE_LINE + SECOND)
    approved_as_planned(world)
    named_at_done(capsys, world)
    committed(world, RECEIVE, REPAIRED, "test: receive on the new base")
    committed(world, LINE, "grep -c receive README.md\n", "test: one line, changed")
    refused = polish(capsys, world, "--done")["refusal"]
    assert refused["code"] == "frozen", refused
    assert LINE in refused["why"]
    assert RECEIVE not in refused["why"]


def test_criterion_5_a_repair_after_which_the_test_passes_on_the_base_stays_red(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    with_test(world)
    named_at_done(capsys, world)
    committed(world, RECEIVE, "true\n", "test: receive, always")
    refused = polish(capsys, world, "--done")["refusal"]
    assert refused["code"] == "criteria", refused
    assert refused["fix"] != polish_rules.unheld("").fix
    assert len(record_of(world)["landing"]["base_broken"]) == 1


def test_criterion_6_a_repair_that_adds_a_file_to_the_test_line_passes_on_record(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    with_test(world)
    named_at_done(capsys, world)
    part = "tests/part.sh"
    committed(world, part, REPAIRED, "test: the part")
    plan = (world.worktree / PLAN).read_text()
    grown = RECEIVE_LINE.replace(f"`{RECEIVE}`\n", f"`{RECEIVE}`, `{part}`\n")
    assert RECEIVE_LINE in plan
    committed(world, PLAN, plan.replace(RECEIVE_LINE, grown), "docs: the test's line")
    committed(world, RECEIVE, f"sh {part}\n", "test: receive calls its part")
    done = polish(capsys, world, "--done")
    assert done["ok"] is True, done
    (criterion,) = record_of(world)["task"]["criteria"]["criteria"]
    assert criterion["tests"][0]["files"] == [RECEIVE, part]
    checked = checks(capsys, world)
    assert checked["ok"] is True, checked


def test_criterion_7_a_base_that_moves_after_the_pass_is_named_in_the_checks(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    with_test(world)
    assert polish(capsys, world)["ok"] is True
    committed(world, "NOTES.md", "a note the pass corrected\n", "docs: a note")
    done = polish(capsys, world, "--done")
    assert done["ok"] is True, done
    base_breaks(world)
    run_git(world.worktree, "fetch", "--quiet", "origin")
    assert due(capsys, world) == "base"
    based = lem(capsys, world.checkout, "land", "base", SLUG)
    assert based["ok"] is True, based
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "base-broke", refused
    landing = record_of(world)["landing"]
    (entry,) = landing["base_broken"]
    assert entry["criterion"] == 1
    assert entry["reference"] == landing["polished"]["after"]
    committed(world, RECEIVE, REPAIRED, "test: receive on the new base")
    checked = checks(capsys, world)
    assert checked["ok"] is True, checked
