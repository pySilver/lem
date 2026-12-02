"""Whether a due start, base or checks is the fixed kind that `lem land run` takes, or why it
needs a judgment or the owner (`model/landing/fixed.py`), and what the command's look makes of
each (`app/landing/fixed_look.py`), by
the rule (`model/landing/taker.py`): the clean case of each step, and each judgment beside it."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.app.landing import fixed_look
from lem.model.landing import fixed, phases
from lem.model.landing.feature_seen import Feature
from lem.model.landing.world import Rules
from lem.records.holds import Blocked
from lem.records.journal.landing import CheckEnd
from lem.records.landing.start import Resolution
from lem.records.work import Span
from unit.landing.worlds import (
    BASE,
    CHECKED,
    MOMENT,
    OTHER,
    PREPARED,
    TIP,
    task,
    world,
)

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

UNBASED = {**PREPARED, "based": None}
UNCHECKED = {**PREPARED, "checked": None}
RED = replace(CHECKED, outcome="red")


def with_task(record: Record, **fields: object) -> Record:
    """The record with `fields` over its task."""
    return replace(record, task=replace(record.task, **fields))


def judged(record: Record, found: World) -> tuple[str, str | None]:
    """The due step of the record in the world `found`, and why it needs a judgment (None for
    the fixed kind)."""
    due = phases.due(record, found)
    assert due.step in fixed.STEPS, due
    return due.step, fixed.judged(record, found, due.step)


@pytest.mark.parametrize(
    ("record", "found", "step"),
    [
        (task("ready"), world(), "start"),
        (task(**UNBASED), world(), "base"),
        (task(**UNBASED), world(base_in_tip=False), "base"),
        (task(**UNCHECKED), world(), "checks"),
        (task(**{**PREPARED, "checked": replace(RED, tip=OTHER)}), world(), "checks"),
        (
            task(**{**PREPARED, "checked": replace(CHECKED, inputs="x")}),
            world(),
            "checks",
        ),
    ],
    ids=[
        "the start of a ready task",
        "a base on record for the first time",
        "a clean rebase onto a moved base",
        "the first run of the checks",
        "checks on a tip that a red run did not see",
        "checks whose definitions changed after a passed run",
    ],
)
def test_the_fixed_kind_of_each_step_is_the_commands(
    record: Record, found: World, step: str
) -> None:
    assert judged(record, found) == (step, None)
    due, takes = fixed_look.taking(record, found)
    assert takes is True
    assert due.actor == "session"


@pytest.mark.parametrize(
    ("record", "found", "expected"),
    [
        (task("ready"), world(clean=False), ("start", "nobody committed")),
        (task("ready"), world(tip=None), ("start", "no worktree")),
        (
            task("ready"),
            world(rules=Rules(base="main")),
            ("start", "no command of the checks"),
        ),
        (task(**UNBASED), world(rebasing=True), ("base", "in progress")),
        (task(**UNBASED), world(remote=OTHER), ("base", "Lem did not push")),
        (
            task(
                **UNBASED,
                resolution=Resolution(files=("a",), before=TIP, after=TIP, base=BASE),
            ),
            world(),
            ("base", "waits for its builder"),
        ),
        (task(**UNBASED, setup_due=BASE), world(), ("base", "setup")),
        (
            task(**UNBASED),
            world(base_in_tip=False, base_conflict=True),
            ("base", "conflict"),
        ),
        (task(**UNBASED), world(tip=BASE), ("base", "no commit of its own")),
        (task(**{**PREPARED, "checked": RED}), world(), ("checks", "is red")),
        (
            task(**{**PREPARED, "checked": replace(RED, outcome="stopped")}),
            world(),
            ("checks", "is stopped"),
        ),
        (
            task(**{**PREPARED, "checked": replace(RED, outcome="refused")}),
            world(),
            ("checks", "is refused"),
        ),
    ],
    ids=[
        "a worktree with changes",
        "no worktree",
        "no command of the checks",
        "a rebase in progress",
        "a teammate's commit on origin's branch",
        "a conflict that waits for its builder",
        "a setup that waits",
        "a conflict with the base",
        "no commit of its own",
        "a red run on this tip",
        "a stopped run on this tip",
        "a refused run on this tip",
    ],
)
def test_a_judgment_leaves_the_step_to_the_session(
    record: Record, found: World, expected: tuple[str, str]
) -> None:
    step, part = expected
    found_step, why = judged(record, found)
    assert found_step == step
    assert why is not None
    assert part in why
    due, takes = fixed_look.taking(record, found)
    assert takes is False
    assert due.why.endswith(f"; the session takes it: {why}")


def test_a_protected_branch_leaves_the_start_to_the_session() -> None:
    rules = Rules(base="main", commands=("true",), protected=(world().branch,))
    found = world(rules=rules)
    assert "branch.protected" in (fixed.started(task("ready"), found) or "")


@pytest.mark.parametrize(
    ("record", "part"),
    [
        (
            with_task(task(**UNCHECKED), hold=Blocked(why="w", fix="f", since=MOMENT)),
            "hold",
        ),
        (
            with_task(
                task(**UNCHECKED),
                spans=(Span(name="builder", job="the repair", start=MOMENT),),
            ),
            "builder works",
        ),
        (task("open", **UNCHECKED), "open"),
        (task("landing", **{**UNCHECKED, "phase": "open"}), "open"),
        (with_task(task(**UNCHECKED), part_of="the-feature"), "a part of a feature"),
    ],
    ids=[
        "a hold",
        "a builder at work",
        "an open task",
        "an open landing",
        "a part of a feature",
    ],
)
def test_no_step_of_a_task_that_is_not_free_is_the_commands(
    record: Record, part: str
) -> None:
    why = fixed.judged(record, world(), "checks")
    assert why is not None
    assert part in why


def test_a_builder_whose_span_ended_leaves_the_step_to_the_command() -> None:
    span = Span(name="builder", job="the repair", start=MOMENT, end=MOMENT)
    record = with_task(task(**UNCHECKED), spans=(span,))
    assert fixed.judged(record, world(), "checks") is None


def test_a_feature_lands_by_its_own_steps() -> None:
    found = world(feature=Feature())
    assert "feature" in (fixed.judged(task(**UNBASED), found, "base") or "")


def stopped_on(record: Record, tip: str | None) -> Record:
    """The record with the owner's stop of the checks on `tip` as its newest end."""
    end = CheckEnd(at=MOMENT, outcome="stopped", say="stopped", tip=tip)
    return replace(record, journal=(*record.journal, end))


@pytest.mark.parametrize(
    "record",
    [
        task(**UNCHECKED),
        task(**UNBASED),
        task(**{**PREPARED, "checked": replace(CHECKED, inputs="x")}),
    ],
    ids=[
        "checks after a stop at the gate",
        "a base after a stop",
        "checks whose definitions changed after the stop",
    ],
)
def test_the_owners_stop_holds_on_its_tip_and_a_new_tip_goes_on(
    record: Record,
) -> None:
    stopped = stopped_on(record, TIP)
    assert judged(stopped, world())[1] == fixed.STOPPED
    assert judged(stopped, world(tip=OTHER))[1] is None


def test_a_stop_of_a_record_of_the_release_before_names_no_tip_and_holds_nothing() -> (
    None
):
    """An earlier Lem wrote a stop at the gate with no tip: nothing tells which tip it stopped."""
    record = stopped_on(task(**UNCHECKED), None)
    assert judged(record, world()) == ("checks", None)


def test_a_newer_end_after_the_stop_lets_the_command_go_on() -> None:
    record = stopped_on(task(**UNCHECKED), TIP)
    passed = CheckEnd(at=MOMENT, outcome="red", say="red", tip=OTHER)
    record = replace(record, journal=(*record.journal, passed))
    assert fixed.stopped(record, world()) is False
