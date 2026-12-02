"""A due step that its session does not start shows as a row of what waits, and a hold by hand is
on the record (the plan's step 5, gate 4, 2026-12-01).

Trace 2 of the inventory: the merge agent's read was due, and the task's session showed no sign
for 24 minutes and more, with nothing that showed it. Here, on real git and `LocalForge`: the
task is open, its merge read is due, its live session shows no sign for the guard's 45 minutes,
and `lem waiting` names the step; the owner's park ends the row and `lem land next` waits; his
resume gives the due step back.
"""

import json
from datetime import timedelta
from typing import TYPE_CHECKING

from journeys.test_skeleton import SLUG, lem, made, upto
from lem.app.landing import frame
from lem.app.sessions import acts, log
from lem.kernel import clock
from lem.model.owner.stalled import QUIET_SECONDS
from lem.ports.terminal import Opening
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from journeys.test_skeleton import World

type Capsys = pytest.CaptureFixture[str]
QUIET = timedelta(seconds=QUIET_SECONDS)
SAID = "Its step merge-review is due, and its session did not start it"


def live_session(world: World) -> None:
    """The task's session in the terminal, with its agent, opened now."""
    terminal = frame.bound(places.workspace(world.checkout)).terminal
    opening = Opening(
        name=SLUG, cwd=str(world.checkout), command=("claude",), workspace="test"
    )
    session = terminal.open(opening)
    log.reached(
        world.task_folder,
        acts.Open(
            at=clock.now(),
            session=session,
            name=SLUG,
            phase="land",
            why="new",
            workspace="test",
        ),
    )


def waiting(capsys: Capsys, world: World) -> str:
    """What `lem waiting --task SLUG` prints, as one text."""
    return json.dumps(lem(capsys, world.checkout, "waiting", "--task", SLUG))


def test_a_due_merge_read_with_no_sign_shows_a_park_ends_it_and_a_resume_gives_it_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "merge-review")
    live_session(world)
    start = clock.now()
    due = lem(capsys, world.checkout, "land", "next", SLUG)["result"]
    assert (due["step"], due["actor"]) == ("merge-review", "session")
    assert SAID not in waiting(capsys, world)

    monkeypatch.setattr(clock, "now", lambda: start + QUIET + timedelta(minutes=1))
    shown = waiting(capsys, world)
    assert SAID in shown
    assert '"stalled"' in shown

    parked = lem(capsys, world.checkout, "task", "park", SLUG, "--why", "hold it")
    assert parked["ok"], parked
    assert SAID not in waiting(capsys, world)
    held = lem(capsys, world.checkout, "land", "next", SLUG)
    assert held["next"]["do"] == "wait"
    assert "actor" not in held["result"]

    monkeypatch.setattr(clock, "now", lambda: start + 3 * QUIET)
    assert SAID not in waiting(capsys, world)
    resumed = lem(capsys, world.checkout, "task", "resume", SLUG)
    assert resumed["ok"], resumed
    back = lem(capsys, world.checkout, "land", "next", SLUG)["result"]
    assert (back["step"], back["actor"]) == ("merge-review", "session")
