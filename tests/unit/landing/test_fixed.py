"""Whether a due start, base or checks is the fixed kind that `lem land run` takes, or why it
needs a judgment or the owner (`model/landing/fixed.py`), and what the command's look makes of
each (`app/landing/fixed_look.py`): the clean case of each step, a run on this tip that did not
pass, the owner's stop, and a task that is not free. A step that refuses by itself (a worktree
with changes, a conflict, a failed setup) is the fixed kind here: its own refusal stops the
command (`journeys.test_land_run`)."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.model.landing import fixed, phases
from lem.model.landing.feature_seen import Feature
from lem.records.holds import Blocked
from lem.records.journal.landing import CheckEnd, CommandEnd
from lem.records.journal.task import StateNoted
from lem.records.work import Span
from unit.landing.worlds import (
    CHECKED,
    MOMENT,
    OTHER,
    PREPARED,
    TIP,
    task,
    world,
)

if TYPE_CHECKING:
    from lem.model.landing.checks_said import Ending
    from lem.model.landing.world import World
    from lem.records.record import Record

UNBASED = {**PREPARED, "based": None}
UNCHECKED = {**PREPARED, "checked": None}
RED = replace(CHECKED, outcome="red")
SUITE = CommandEnd(name="true", passed=False, last="", output="checks/r1-1.log")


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
        (task("ready"), world(clean=False), "start"),
        (task(**UNBASED), world(base_in_tip=False, base_conflict=True), "base"),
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
        "a start that refuses a worktree with changes by itself",
        "a base that refuses a conflict by itself",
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
    due, takes = fixed.taking(record, found)
    assert takes is True
    assert due.actor == "session"


def ended_on(record: Record, outcome: Ending, tip: str) -> Record:
    """The record with an end of the checks of `outcome` on `tip` as its newest end, after its
    one command ran."""
    end = CheckEnd(at=MOMENT, outcome=outcome, say=outcome, tip=tip, commands=(SUITE,))
    return replace(record, journal=(*record.journal, end))


def red_on(outcome: Ending) -> Record:
    """A task whose last run of the checks on the tip of now ended `outcome`, in its record
    and its journal."""
    record = task(**{**PREPARED, "checked": replace(RED, outcome=outcome)})
    return ended_on(record, outcome, TIP)


@pytest.mark.parametrize(
    ("record", "found", "expected"),
    [
        (red_on("red"), world(), ("checks", "is red")),
        (red_on("stopped"), world(), ("checks", "owner stopped")),
        (red_on("refused"), world(), ("checks", "is refused")),
    ],
    ids=[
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
    due, takes = fixed.taking(record, found)
    assert takes is False
    assert due.why.endswith(f"; the session takes it: {why}")


@pytest.mark.parametrize(
    ("record", "part"),
    [
        (
            with_task(task(**UNCHECKED), hold=Blocked(why="w", fix="f", since=MOMENT)),
            "hold",
        ),
        (task("open", **UNCHECKED), "open"),
        (task("landing", **{**UNCHECKED, "phase": "open"}), "open"),
        (with_task(task(**UNCHECKED), part_of="the-feature"), "a part of a feature"),
    ],
    ids=[
        "a hold",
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


def test_a_stop_that_names_no_tip_holds_until_a_run_begins_after_it() -> None:
    """A stop at the gate that an earlier Lem wrote names no tip: unknown is the safe side."""
    record = stopped_on(task(**UNCHECKED), None)
    assert judged(record, world()) == ("checks", fixed.STOPPED)
    assert judged(record, world(tip=OTHER))[1] == fixed.STOPPED
    later = MOMENT + timedelta(minutes=1)
    begun = with_task(record, spans=(Span(name="checks", start=later),))
    assert judged(begun, world())[1] is None


def test_a_newer_end_after_the_stop_lets_the_command_go_on() -> None:
    record = stopped_on(task(**UNCHECKED), TIP)
    passed = CheckEnd(at=MOMENT, outcome="passed", say="passed", tip=TIP)
    record = replace(record, journal=(*record.journal, passed))
    assert fixed.holding(record, world()) is None


@pytest.mark.parametrize("outcome", ["red", "refused"])
def test_a_red_or_refused_end_holds_the_base_too_until_a_repair_commits(
    outcome: Ending,
) -> None:
    """A move of origin's base makes `base` due after a red run on the tip: the command does
    not rebase past the repair."""
    record = ended_on(task(**UNBASED), outcome, TIP)
    moved = world(base_in_tip=False)
    assert judged(record, moved) == (
        "base",
        f"the last run of the checks on this tip is {outcome}",
    )
    assert judged(record, world(base_in_tip=False, tip=OTHER))[1] is None


def test_the_owners_word_to_go_on_ends_his_stop_and_not_a_red_end() -> None:
    stopped = stopped_on(task(**UNBASED), TIP)
    assert fixed.judged(stopped, world(), "base", go_on=True) is None
    red = ended_on(task(**UNBASED), "red", TIP)
    assert fixed.judged(red, world(), "base", go_on=True) is not None


def test_a_refusal_before_the_commands_holds_nothing_and_is_taken_again() -> None:
    """`criteria-differ`, the criteria's tests, the bar: read in about a second, and its cause
    can go with no commit (the builder puts `criteria.md` back): the command takes the step
    again and gives the refusal of now."""
    early = CheckEnd(at=MOMENT, outcome="refused", say="refused", tip=TIP)
    record = task(**UNCHECKED)
    record = replace(record, journal=(*record.journal, early))
    assert fixed.holding(record, world()) is None
    assert judged(record, world()) == ("checks", None)


def test_a_red_run_the_session_judged_the_bases_holds_nothing_once_the_block_is_cleared() -> (
    None
):
    """`lem task red-base` after the red run, its repair landed, its block cleared: the tip is
    the same, and the command takes the base onto the repaired base."""
    red = ended_on(task(**UNBASED), "red", TIP)
    later = MOMENT + timedelta(minutes=1)
    blocked = StateNoted(
        at=later, status="ready", hold="blocked", line="the base is red"
    )
    cleared = StateNoted(at=later, status="ready", line="the base is green again")
    record = replace(red, journal=(*red.journal, blocked, cleared))
    assert fixed.holding(red, world(base_in_tip=False)) is not None
    assert fixed.holding(record, world(base_in_tip=False)) is None
