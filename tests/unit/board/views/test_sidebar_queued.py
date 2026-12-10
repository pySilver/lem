"""The queued part of the sidebar's line, the hover of a lone workspace's name
(`docs/plans/2026-12-10-unreachable-board-card-queue-count.md`, task 1; criterion 7, decision
10): it counts the queued tasks after the building part when there are any, and leaves the
part out when there are none, as the line leaves out each part that is zero."""

from fakes.records import record
from lem.board.views.frame import counted, sidebar
from lem.board.views.world import Seen
from unit.board.views.small import gone, live, world

BUILDING = tuple(
    Seen(record=record(f"build-{number}", status="building"), session=live())
    for number in range(7)
)
LANDING = (Seen(record=record("refund-rounding", status="landing"), session=gone()),)
QUEUED = tuple(
    Seen(
        record=record(f"queued-{number}", status="queued", after=("build-0",)),
        session=gone(),
    )
    for number in range(2)
)


def test_criterion_7_the_sidebar_counts_2_queued_tasks_after_the_building_part() -> (
    None
):
    counts = counted.counted(world(*BUILDING, *QUEUED, *LANDING))
    assert sidebar.runs(counts) == "7 build · 2 queued · 1 in checks and review"


def test_criterion_7_the_sidebar_leaves_the_queued_part_out_with_none() -> None:
    counts = counted.counted(world(*BUILDING, *LANDING))
    assert sidebar.runs(counts) == "7 build · 1 in checks and review"
