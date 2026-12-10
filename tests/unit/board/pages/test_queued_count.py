"""The queued count of a workspace's stats line, on the page at `/` and in the menu
(`docs/plans/2026-12-10-unreachable-board-card-queue-count.md`, task 1; criterion 5): the line
counts every task in the state queued, wherever the board stands it, between the building
and the checks parts, and says "0 queued" as it says "0" for its other counts."""

from fakes.records import record
from lem.app.owner import forge
from lem.app.owner.looking import Looked
from lem.board.counts import Row, count_of
from lem.board.pages import spaces
from lem.board.views.frame.counted import counted
from lem.board.views.world import Seen
from lem.model.owner.looks import Look
from unit.board.views.small import gone, live, world

LEM = Row(
    name="lem",
    path="/work/lem",
    host="studio",
    url="/studio/lem/",
    waits=16,
    building=7,
    queued=2,
    checks=0,
    running=7,
)


def test_criterion_5_the_line_counts_the_queued_tasks_between_building_and_checks() -> (
    None
):
    assert spaces.says(LEM) == (
        "16 wait for you · 7 building · 2 queued · 0 in checks and review"
    )


def test_criterion_5_a_workspace_with_no_queued_task_says_0_queued() -> None:
    none_queued = Row(
        name="lem", host="studio", waits=16, building=7, queued=0, checks=0, running=7
    )
    assert spaces.says(none_queued) == (
        "16 wait for you · 7 building · 0 queued · 0 in checks and review"
    )


def test_criterion_5_the_open_page_counts_each_queued_task_also_one_under_waits() -> (
    None
):
    """gift-export is queued after gift-note, which was dropped, so the board stands it under
    what waits for the owner (decision 8); gift-wrap is queued after gift-export. Both count
    as queued, and refund-rounding builds."""
    tasks = (
        Seen(record=record("gift-note", status="dropped"), session=gone()),
        Seen(
            record=record("gift-export", status="queued", after=("gift-note",)),
            session=gone(),
        ),
        Seen(
            record=record("gift-wrap", status="queued", after=("gift-export",)),
            session=gone(),
        ),
        Seen(record=record("refund-rounding", status="building"), session=live()),
    )
    seen = world(*tasks)
    assert counted(seen).count("build", "queued") == 1
    row = spaces.current(seen)
    assert row.queued == 2
    assert spaces.says(row) == (
        "1 wait for you · 1 building · 2 queued · 0 in checks and review"
    )


def test_criterion_5_the_open_page_with_no_queued_task_says_0_queued() -> None:
    building = Seen(record=record("refund-rounding", status="building"), session=live())
    row = spaces.current(world(building))
    assert spaces.says(row) == (
        "0 wait for you · 1 building · 0 queued · 0 in checks and review"
    )


def test_criterion_5_another_workspace_of_the_menu_counts_its_queued_tasks() -> None:
    """The rows of the menu's other workspaces come from `count_of`, by status."""
    statuses = ("building", "queued", "queued", "landing")
    looks = tuple(
        Look(record=record(f"task-{number}", status=status))
        for number, status in enumerate(statuses)
    )
    count = count_of(Looked(looks=looks, forge=forge.Look()))
    assert (count.building, count.queued, count.checks, count.running) == (1, 2, 1, 2)
