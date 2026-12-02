"""A due step that its session does not start shows as a row of what waits (the plan's step 5,
gate 4, 2026-12-01).

Trace 2 of the inventory: the merge agent's read was due, and the task's session showed no sign
for 24 minutes and more, with nothing that showed it. Here, on real git and `LocalForge`: the
task is open, its merge read is due, its live session's signs read and show no work for the
guard's 45 minutes, and `lem waiting` names the step; a sign of work ends the row.
"""

import json
from datetime import timedelta
from typing import TYPE_CHECKING

from fakes import sessions as on_record
from fakes.harness import FakeHarness
from journeys.test_skeleton import SLUG, lem, made, upto
from lem.app.landing import frame
from lem.app.sessions import acts, log
from lem.kernel import clock
from lem.model.owner.stalled import QUIET_SECONDS
from lem.ports.harness import Signs, Transcript
from lem.ports.terminal import Opening
from lem.records.sessions import SessionLine
from lem.store import places

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    import pytest

    from journeys.test_skeleton import World

type Capsys = pytest.CaptureFixture[str]
QUIET = timedelta(seconds=QUIET_SECONDS)
SAID = "Its step merge-review is due, and its session did not start it"


def live_session(
    world: World, monkeypatch: pytest.MonkeyPatch, at: datetime
) -> FakeHarness:
    """The task's session in the terminal, with its agent, opened at `at`, and one transcript
    whose signs read: its newest sign at `at`, its turn ended."""
    ports = frame.bound(places.workspace(world.checkout))
    opening = Opening(
        name=SLUG, cwd=str(world.checkout), command=("claude",), workspace="test"
    )
    session = ports.terminal.open(opening)
    log.reached(
        world.task_folder,
        acts.Open(
            at=at, session=session, name=SLUG, phase="land", why="new", workspace="test"
        ),
    )
    line = SessionLine(
        at=at, source="startup", claude="c1", transcript="t", pane=session, task=SLUG
    )
    on_record.append(world.task_folder, line)
    harness = ports.harness
    assert isinstance(harness, FakeHarness)
    harness.by_task[SLUG] = (Transcript(path="t", claude="c1"),)
    harness.signs_of["t"] = Signs(sign=at, turn="ended")
    monkeypatch.setattr(
        harness, "main_sign", lambda one: harness.signs(one).sign, raising=False
    )
    return harness


def waiting(capsys: Capsys, world: World) -> str:
    """What `lem waiting --task SLUG` prints, as one text."""
    return json.dumps(lem(capsys, world.checkout, "waiting", "--task", SLUG))


def test_a_due_merge_read_with_no_sign_shows_and_a_sign_of_work_ends_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "merge-review")
    start = clock.now()
    harness = live_session(world, monkeypatch, start)
    due = lem(capsys, world.checkout, "land", "next", SLUG)["result"]
    assert (due["step"], due["actor"]) == ("merge-review", "session")
    assert SAID not in waiting(capsys, world)

    later = start + QUIET + timedelta(minutes=1)
    monkeypatch.setattr(clock, "now", lambda: later)
    shown = waiting(capsys, world)
    assert SAID in shown
    assert '"stalled"' in shown

    harness.signs_of["t"] = Signs(sign=later, turn="ended")
    assert SAID not in waiting(capsys, world)
