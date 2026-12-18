"""The one order rule of `docs/plans/2026-12-13-one-order-rule-for-the-merge-line-and-the-queue.md`
(decision 13): each case calls `order.decide` with the facts of one criterion's case and reads the
steps it gives.

A queued task gets its turn only when no hold keeps it and nothing it waits for still runs, and a
task that runs without the owner also gets the turn to decide about a dropped task it waits for
(criterion 1; the order of one feature's parts is `tests/unit/board/duties/test_queue_order.py`).
While a task holds the front of the merge line, only it is tried (criterion 2); with no front, a
task whose checks passed on the base as it is now is tried first (criterion 3). A landing another
task waits for starts first in the machine's line, though it joined it later, and a test run is
never waited for (criterion 5).
"""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

from fakes.records import MOMENT, record
from lem.model.landing import order, order_runs
from lem.model.landing.line_records import Entry, Room
from lem.model.task import red_base
from lem.records.holds import Blocked, BreakerHold

if TYPE_CHECKING:
    from lem.model.landing.order_step import Kind
    from lem.records.record import Record

# The tasks of the criteria's cases.
SAVE = "save-endpoint"
IOS = "ios-save-button"
GIFT = "gift-note-in-export"
EXPORT = "export-notes"
REPORT = "report-dates"
REPAIR = "repair-red-base"
REPO = "/work/shop"
# Criterion 5's clock: 10:00 and 10:02, in seconds of the epoch.
TEN = MOMENT.timestamp()
TEN_TWO = (MOMENT + timedelta(minutes=2)).timestamp()


def queued_after(*, autonomous: bool = False, held: bool = False) -> Record:
    """ios-save-button, queued after save-endpoint."""
    hold = BreakerHold(number=3, since=MOMENT) if held else None
    return record(IOS, after=(SAVE,), autonomous=autonomous, hold=hold)


TURNS = {
    "save-endpoint still builds": (
        (queued_after(), record(SAVE, status="building")),
        "wait",
    ),
    "save-endpoint landed": ((queued_after(), record(SAVE, status="landed")), "turn"),
    "save-endpoint ended answered": (
        (queued_after(), record(SAVE, status="answered")),
        "turn",
    ),
    "a breaker holds it": (
        (queued_after(held=True), record(SAVE, status="landed")),
        "wait",
    ),
    "save-endpoint was dropped, with the owner": (
        (queued_after(), record(SAVE, status="dropped")),
        "wait",
    ),
    "save-endpoint was dropped, without the owner": (
        (queued_after(autonomous=True), record(SAVE, status="dropped")),
        "turn",
    ),
}


@pytest.mark.parametrize("row", TURNS)
def test_a_queued_task_gets_its_turn_only_when_nothing_it_waits_for_still_runs(
    row: str,
) -> None:
    records, step = TURNS[row]
    steps = order.decide(order.Facts(queued=records)).steps
    assert [(one.subject, one.step) for one in steps] == [(IOS, step)]


@pytest.mark.parametrize(
    ("tried", "front", "steps"),
    [
        pytest.param(
            (order.Tried(slug=EXPORT, current=True), order.Tried(slug=GIFT)),
            GIFT,
            {"try": (GIFT,), "behind": (EXPORT,)},
            id="a-task-holds-the-front",
        ),
        pytest.param(
            (order.Tried(slug=EXPORT), order.Tried(slug=REPORT, current=True)),
            None,
            {"try": (REPORT, EXPORT)},
            id="no-front",
        ),
    ],
)
def test_the_front_alone_is_tried_and_with_none_the_current_base_goes_first(
    tried: tuple[order.Tried, ...],
    front: str | None,
    steps: dict[Kind, tuple[str, ...]],
) -> None:
    found = order.decide(order.Facts(tried=tried, front=front))
    assert {step: found.of(step) for step in steps} == steps


def test_a_landing_another_task_waits_for_starts_first_and_no_test_run_is_waited_for() -> (
    None
):
    export = Entry(task=EXPORT, repo=REPO, since=TEN)
    repair = Entry(task=REPAIR, repo=REPO, since=TEN_TWO)
    tests = Entry(task=REPAIR, repo=REPO, since=TEN, test=True)
    blocked = Blocked(
        why=red_base.WHY, fix="after the repair", after=REPAIR, since=MOMENT
    )
    shop = order_runs.Repository(
        repo=REPO, records=(record(REPORT, status="ready", hold=blocked),)
    )
    runs = order_runs.Runs(
        line=(export, repair, tests),
        own=export,
        room=Room(places=1, held=0),
        read=(shop,),
    )
    steps = order.decide(order.Facts(runs=runs)).runs()
    landings = [
        (entry.task, step.step, step.why) for entry, step in steps if not entry.test
    ]
    assert landings[0][:2] == (REPAIR, "start")
    assert landings[1] == (EXPORT, "behind", "wanted")
    assert [entry.wanted for entry, _ in steps if entry.test] == [False]
