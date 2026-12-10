"""The panel of a queued task whose start the board attempted and could not complete."""

from dataclasses import replace

from fakes.records import record
from lem.board.views import owed, standing
from lem.board.views.panel import head
from lem.board.views.world import Seen
from unit.board.views.small import gone, world


def test_a_failed_start_replaces_the_runs_wait_in_the_task_panel() -> None:
    before = Seen(record=record("gift-note", status="landed"))
    queued = Seen(
        record=record("gift-export", status="queued", after=("gift-note",)),
        session=gone(),
    )
    failure = (
        "the board could not start gift-export because no workspace of agterm is known"
    )
    page = replace(world(before, queued), queue_failures={"gift-export": failure})
    rows = owed.of_task(page, "gift-export")
    line = head.head(page, queued, rows, standing.standing(queued, rows)).key_line
    assert line is not None
    assert line.text == (
        "The board could not start gift-export because no workspace of agterm is known"
    )
