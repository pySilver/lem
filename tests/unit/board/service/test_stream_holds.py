"""The page's stream drops a render that comes while a form posts or the task's frame fetches a panel,
and then opens again with `since=`, at the same address too; a hidden tab holds no stream (criteria 6
and 7 of `docs/plans/2026-11-29-board-card-opens-at-once.md`, task 5).

`stream_holds.mjs` runs `tools/board-kit/controllers/stream.js` under Node with a stand-in page, one
case for each test, and prints the query of each open of the stream and what the controller held."""

import json
import subprocess
from pathlib import Path
from typing import TypedDict

import httpx
import pytest

SCRIPT = Path(__file__).with_name("stream_holds.mjs")
CONTROLLER = SCRIPT.parents[4] / "tools/board-kit/controllers/stream.js"
WORKSPACE = "/studio/shop/"
TASK = "/studio/shop/tasks/gift-note"


class Away(TypedDict):
    closed: int
    opens: int


class Ran(TypedDict):
    opens: list[str]
    held: list[bool]
    closed: int
    rendered: list[str]
    shown: list[str]
    after: list[str]
    away: Away | None


def ran(scenario: str) -> Ran:
    printed = subprocess.check_output(
        ["node", str(SCRIPT), str(CONTROLLER), scenario], text=True
    )
    return json.loads(printed)


def opens_of(found: Ran) -> list[tuple[str, str]]:
    """Each open's address and whether it named the page's tokens or `since`."""
    queries = [httpx.QueryParams(query) for query in found["opens"]]
    return [
        (query["at"], "since" if "since" in query else "rendered") for query in queries
    ]


def test_a_push_dropped_in_a_post_answered_by_the_frame_opens_with_since() -> None:
    found = ran("post-frame")
    assert found["held"] == [True]
    assert opens_of(found) == [(TASK, "rendered"), (TASK, "since")]


@pytest.mark.parametrize(("scenario", "held"), [("fetch-push", [True]), ("cancel", [])])
def test_a_drop_or_a_cancel_in_the_frames_fetch_opens_with_since(
    scenario: str, held: list[bool]
) -> None:
    found = ran(scenario)
    assert found["held"] == held
    assert opens_of(found) == [(WORKSPACE, "rendered"), (TASK, "since")]


def test_a_frames_fetch_with_nothing_dropped_opens_with_the_pages_tokens() -> None:
    assert opens_of(ran("fetch-quiet")) == [(WORKSPACE, "rendered"), (TASK, "rendered")]


def test_a_frames_fetch_that_fails_drops_its_held_refresh() -> None:
    found = ran("fetch-error")
    assert found["held"] == [True]
    assert found["rendered"] == []
    assert opens_of(found) == [(WORKSPACE, "rendered"), (WORKSPACE, "since")]


def test_a_hidden_tab_holds_no_stream_and_shows_loading_when_shown_again() -> None:
    found = ran("hidden")
    assert found["away"] == {"closed": 1, "opens": 1}
    assert opens_of(found) == [(WORKSPACE, "rendered"), (WORKSPACE, "since")]
    assert found["shown"] == ["board-loading"]
    assert found["after"] == []
