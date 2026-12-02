"""Whether a due start, base or checks is the fixed kind that the board server takes, or why the
task's session takes it (`model/landing/fixed.py`), and the actor `lem land next` gives each by
the rule (`model/landing/taker.py`): the clean case of each step, and each judgment beside it."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.app.landing import next as next_step
from lem.model.landing import fixed, phases
from lem.model.landing.feature_seen import Feature
from lem.model.landing.world import Rules
from lem.records.holds import Blocked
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
    """The due step of the record in the world `found`, and why the session takes it (None
    for the server's)."""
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
def test_the_fixed_kind_of_each_step_is_the_servers(
    record: Record, found: World, step: str
) -> None:
    assert judged(record, found) == (step, None)
    assert next_step.taken(record, found).actor == "server"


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
    taken = next_step.taken(record, found)
    assert taken.actor == "session"
    assert taken.why.endswith(f"; the session takes it: {why}")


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
    ],
    ids=["a hold", "a builder at work", "an open task", "an open landing"],
)
def test_no_step_of_a_task_that_is_not_free_is_the_servers(
    record: Record, part: str
) -> None:
    why = fixed.judged(record, world(), "checks")
    assert why is not None
    assert part in why


def test_a_builder_whose_span_ended_leaves_the_step_to_the_server() -> None:
    span = Span(name="builder", job="the repair", start=MOMENT, end=MOMENT)
    record = with_task(task(**UNCHECKED), spans=(span,))
    assert fixed.judged(record, world(), "checks") is None


def test_a_feature_lands_by_its_own_steps() -> None:
    found = world(feature=Feature())
    assert "feature" in (fixed.judged(task(**UNBASED), found, "base") or "")
