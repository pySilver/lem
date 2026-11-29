"""The board the server keeps, right after a write: an act of the board leaves the next request
drawing what it wrote, and a task whose record a terminal wrote draws on its page and its frame,
all with the watch running and no tick between; a task with no record is still not found."""

from functools import partial
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from starlette.routing import Route

from lem.board.acts import acting
from lem.board.acts import routes as acts
from lem.board.ask import routes as ask
from lem.records.holds import BreakerHold, Parked
from unit.board.acts.acts import SLUG, made
from unit.board.acts.test_kept_board import boards_of, slugs, workspace_of
from unit.criteria import world

if TYPE_CHECKING:
    from unit.board.acts.conftest import Board

WORDS = "Wrap the invoice footer on a phone"
STARTED = "wrap-the-invoice-footer-on"
OUTSIDE = "opened-in-a-terminal"
KEY = f"breaker:{SLUG}:1:20260101T090000Z"


def watched(board: Board) -> None:
    """A task of the workspace, and the watch's first tick: from now on a request takes the
    board as the watch keeps it."""
    made(board, "earlier-task", status="building")
    boards_of(board).tick()
    assert boards_of(board).running


def drawn(board: Board, address: str, *, frame: bool) -> str:
    """The task's page, or its frame, which must answer 200."""
    headers = {"Turbo-Frame": "task"} if frame else {}
    answer = board.client.get(address, headers=headers)
    assert answer.status_code == 200, answer.text
    return answer.text


def test_a_task_the_board_starts_draws_on_the_page_the_act_leads_to_with_no_tick_between(
    board: Board,
) -> None:
    watched(board)
    answer = board.post("/start", {"words": WORDS})
    assert answer.status_code == 303, answer.text
    location = answer.headers["location"]
    assert urlsplit(location).path == f"{board.base}/tasks/{STARTED}"
    assert STARTED in slugs(workspace_of(board))
    for frame in (False, True):
        assert f'data-task="{STARTED}"' in drawn(board, location, frame=frame)


def test_a_park_from_the_board_is_on_the_kept_board_with_no_tick_between(
    board: Board,
) -> None:
    made(board, status="building", hold=BreakerHold(number=1, since=world.EARLY))
    watched(board)
    fields = {"key": KEY, "option": "park", "confirm": "yes", "words": "later"}
    answer = board.post(f"/tasks/{SLUG}/answer", fields)
    assert answer.status_code == 303, answer.text
    (found,) = (
        record
        for record in workspace_of(board).found.read.readable
        if record.task.slug == SLUG
    )
    assert isinstance(found.task.hold, Parked)


def test_a_task_a_terminal_opened_draws_on_its_page_and_its_frame_before_the_next_tick(
    board: Board,
) -> None:
    watched(board)
    made(board, OUTSIDE, status="shaping")
    address = f"{board.base}/tasks/{OUTSIDE}"
    for frame in (False, True):
        assert f'data-task="{OUTSIDE}"' in drawn(board, address, frame=frame)


def test_a_task_with_no_record_is_not_found_with_the_watch_running(
    board: Board,
) -> None:
    watched(board)
    for headers in ({}, {"Turbo-Frame": "task"}):
        answer = board.client.get(f"{board.base}/tasks/no-such-task", headers=headers)
        assert answer.status_code == 404


def test_every_route_that_writes_runs_through_the_renewal_of_the_kept_board() -> None:
    writes = [
        route
        for route in (*acts.ROUTES, *ask.ROUTES)
        if isinstance(route, Route) and "POST" in (route.methods or set())
    ]
    assert len(writes) == len(acts.ROUTES) + 1
    for route in writes:
        assert isinstance(route.endpoint, partial), route.path
        assert route.endpoint.func is acting.renewed, route.path
