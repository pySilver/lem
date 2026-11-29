"""A stream refresh marks the next visit of the page's address as that refresh only when Turbo renders
it: a refresh that the stream controller holds and drops leaves no mark, so the owner's own `replace`
visit of the same address after it is not taken for a refresh (decision 21 of the task
board-card-opens-at-once, `tools/board-kit/refresh.js`).

`refresh_marks.mjs` runs `tools/board-kit/refresh.js` and `controllers/stream.js` under Node with a
stand-in for Turbo, and prints whether the refresh was held, which renders Turbo made, and whether a
click would cancel the next visit as a refresh visit (`lem:cancel-refresh`)."""

import json
import subprocess
from pathlib import Path
from typing import TypedDict

SCRIPT = Path(__file__).with_name("refresh_marks.mjs")
KIT = SCRIPT.parents[4] / "tools/board-kit"


class Ran(TypedDict):
    held: bool
    rendered: list[str]
    marked: bool


def ran(scenario: str) -> Ran:
    printed = subprocess.check_output(
        ["node", str(SCRIPT), str(KIT), scenario], text=True
    )
    return json.loads(printed)


def test_a_refresh_dropped_in_a_frames_fetch_leaves_the_next_visit_unmarked() -> None:
    found = ran("dropped")
    assert found["held"] is True
    assert found["rendered"] == []
    assert found["marked"] is False, (
        "the owner's visit was taken for the dropped refresh"
    )


def test_a_refresh_turbo_renders_marks_the_visit_it_starts() -> None:
    found = ran("rendered")
    assert found["held"] is False
    assert found["rendered"] == ["refresh"]
    assert found["marked"] is True
