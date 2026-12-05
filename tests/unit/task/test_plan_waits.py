"""A plan to read (criterion 4 of `docs/plans/2026-12-05-one-question-one-place.md`): a lead that
stops after its plan runs `lem task plan-waits SLUG`, which holds the planned task for the owner's
read with the line "the owner reads the plan", in the Inbox's place. The board's server then has
the plan's row, whose Inbox question asks Build or Drop, and the command's `say` is the session's
one line with the board's address of the task's thread. His build, or his drop, ends the wait."""

from typing import TYPE_CHECKING

from fakes.command import lem
from fakes.records import MOMENT
from fakes.served import served
from lem.addons.inbox import body, source
from lem.model.owner import held
from lem.model.owner.looks import Look, Session
from lem.records.holds import BreakerHold, OwnerHold
from lem.records.work import Plan
from unit.task.spaces import made, read, refusal, result, said, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.store import places

SLUG = "price-rounding"
PLAN = Plan(path="docs/plans/2026-12-05-price-rounding.md", tasks=3)
WAITS = ("task", "plan-waits", SLUG)


def planned(tmp_path: Path) -> places.Workspace:
    """A workspace whose task `SLUG` is planned, with its plan on record."""
    where = workspace(tmp_path / "shop")
    made(where, SLUG, status="planned", plan=PLAN)
    return where


def look_of(where: places.Workspace) -> Look:
    """The server's look at the task, while its session lives and works."""
    session = Session(live=True, working=True, since=MOMENT)
    return Look(record=read(where, SLUG), session=session)


def test_criterion_4_the_plan_waits_in_the_inbox_with_the_sessions_one_line(
    tmp_path: Path,
) -> None:
    where = planned(tmp_path)
    board = served(where.checkout)
    ran = lem(*WAITS, cwd=where.checkout)
    assert ran.code == 0, ran
    task = read(where, SLUG).task
    hold = task.hold
    assert isinstance(hold, OwnerHold)
    assert (task.status, hold.on, hold.line, hold.place) == (
        "planned",
        "plan",
        "the owner reads the plan",
        "inbox",
    )
    assert said(ran) == (
        f"The plan of {SLUG} waits for the owner's read: build it, or drop it. Answer in "
        f"the Inbox ({board}/inbox/{SLUG}), or type your answer here."
    )
    assert result(ran)["plan"] == PLAN.path
    look = look_of(where)
    (row,) = held.hold_rows(look)
    assert (row.kind, row.key, row.task) == ("plan", f"plan:{SLUG}", SLUG)
    found = source.RowFacts(row=row, look=look, claude="first", now=MOMENT)
    asked = body.question(found, PLAN.path)
    assert f"Build the plan of {SLUG}, or drop it?" in asked
    assert "- [ ] Build\n- [ ] Drop" in asked


def test_a_second_run_keeps_the_wait_and_its_moment(tmp_path: Path) -> None:
    where = planned(tmp_path)
    once = lem(*WAITS, cwd=where.checkout)
    assert once.code == 0, once
    first = read(where, SLUG)
    again = lem(*WAITS, cwd=where.checkout)
    assert again.code == 0, again
    assert read(where, SLUG) == first
    assert said(again) == said(once)


def test_the_owners_build_ends_the_wait(tmp_path: Path) -> None:
    where = planned(tmp_path)
    assert lem(*WAITS, cwd=where.checkout).code == 0
    built = lem("task", "build", SLUG, cwd=where.checkout)
    assert built.code == 0, built
    task = read(where, SLUG).task
    assert (task.status, task.hold) == ("building", None)
    assert held.hold_rows(look_of(where)) == ()


def test_the_owners_drop_ends_the_wait(tmp_path: Path) -> None:
    where = planned(tmp_path)
    assert lem(*WAITS, cwd=where.checkout).code == 0
    dropped = lem(
        *("task", "move", SLUG, "dropped", "--line", "the owner dropped the plan"),
        cwd=where.checkout,
    )
    assert dropped.code == 0, dropped
    task = read(where, SLUG).task
    assert (task.status, task.hold) == ("dropped", None)
    assert held.hold_rows(look_of(where)) == ()


def test_only_a_planned_task_with_no_other_hold_waits_for_the_read(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    made(where, SLUG, status="building")
    building = refusal(lem(*WAITS, cwd=where.checkout))
    assert building["code"] == "not-planned"
    assert read(where, SLUG).task.hold is None
    other = "gift-note"
    breaker = BreakerHold(number=1, since=MOMENT)
    made(where, other, status="planned", plan=PLAN, hold=breaker)
    kept = refusal(lem("task", "plan-waits", other, cwd=where.checkout))
    assert kept["code"] == "held"
    assert read(where, other).task.hold == breaker
