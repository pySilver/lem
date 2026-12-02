"""`lem land next SLUG --wait` (`app/landing/next_wait.py`): it returns at once for the session's
step, the owner's, and an ended task; it waits while the server takes a start, a base or the
checks, and returns once the record moved on; it writes nothing; it says when no board server
runs, and gives the step to the session then; a step of the server that nothing moves for its
stall time goes to the session, but not while a run holds the step lock. The due step is a
stand-in here; the journeys read the real one (`journeys.test_server_steps`)."""

import json
import os
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

import msgspec
import pytest

from fakes.records import record
from lem.app.landing import next as next_step
from lem.app.landing import next_wait
from lem.model.landing.world import Due
from lem.store import places, steps, tasks
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.records.record import Record

SLUG = "fix-the-login"
CHECKS = Due(step="checks", why="no run covers this tip", actor="server")
READ = Due(step="read", why="the review is due", actor="session")


@dataclass
class Machine:
    """The machine as the wait reads it: a clock that each pause moves, a server that lives
    or not, each start of it, and what each pause does beside."""

    alive: bool = True
    may_start: bool = True
    clock: float = 0.0
    started: int = 0
    pauses: list[float] = field(default_factory=list)
    beside: list[Any] = field(default_factory=list)

    def server(self) -> next_wait.Server:
        return next_wait.Server(
            may_start=self.may_start,
            lives=lambda: self.alive,
            start=self.start,
            now=lambda: self.clock,
            sleep=self.sleep,
        )

    def start(self) -> None:
        self.started += 1

    def sleep(self, seconds: float) -> None:
        self.pauses.append(seconds)
        self.clock += seconds
        if self.beside:
            self.beside.pop(0)()


def stand_in(monkeypatch: pytest.MonkeyPatch, *dues: Due) -> list[int]:
    """The due step as a stand-in: each look of a new revision takes the next of `dues`, the
    last one for good; gives each revision it was asked for."""
    asked: list[int] = []
    left = list(dues)

    def due_with(
        workspace: places.Workspace, found: Record, *, fetch: bool = True
    ) -> tuple[Due, bool]:
        assert fetch is False
        asked.append(found.revision)
        due = left.pop(0) if len(left) > 1 else left[0]
        return due, True

    monkeypatch.setattr(next_step, "due_with", due_with)
    return asked


def task_in(tmp_path: Path) -> places.Workspace:
    """A workspace with the task `landing` on record."""
    where = workspace(tmp_path)
    tasks.create(where.state, record(SLUG, status="landing"))
    return where


def written(where: places.Workspace) -> None:
    """A write of the task's record: its revision moves."""
    current = tasks.read(where.state, SLUG)
    tasks.update(where.state, SLUG, lambda one: one, current.revision)


def printed(said: Envelope) -> dict[str, Any]:
    found = msgspec.json.decode(msgspec.json.encode(said))
    assert isinstance(found, dict)
    return found


def snapshot(where: places.Workspace) -> dict[str, bytes]:
    """Every file of the state folder with its bytes."""
    return {
        str(path): path.read_bytes()
        for path in where.state.rglob("*")
        if path.is_file()
    }


@pytest.mark.parametrize(
    "due",
    [
        READ,
        Due(
            step="merge", why="the merge waits for the owner", by="owner", actor="owner"
        ),
        Due(step="done", why="the landing ended"),
        Due(step="wait", why="behind the front of the merge line"),
        Due(step="checks", why="the checks of this tip are red", actor="session"),
    ],
    ids=["the session's", "the owner's", "an ended task", "a rest", "a red run"],
)
def test_a_step_that_is_not_the_servers_returns_at_once_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, due: Due
) -> None:
    where = task_in(tmp_path)
    stand_in(monkeypatch, due)
    machine = Machine()
    before = snapshot(where)
    found = printed(next_wait.waited(where.checkout, SLUG, machine.server()))
    assert found["result"]["step"] == due.step
    assert "say" not in found
    assert machine.pauses == []
    assert snapshot(where) == before


def test_it_waits_while_the_server_takes_the_checks_and_returns_once_the_record_moved_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where = task_in(tmp_path)
    asked = stand_in(monkeypatch, CHECKS, READ)
    machine = Machine(beside=[lambda: None, lambda: None, lambda: written(where)])
    found = printed(next_wait.waited(where.checkout, SLUG, machine.server()))
    assert found["result"]["step"] == "read"
    assert found["next"]["do"] == "run"
    assert found["next"]["command"] == f"lem land read {SLUG}"
    assert len(machine.pauses) == 3
    assert asked == [1, 2]
    assert machine.started == 0


def test_with_lem_serve_off_it_says_no_server_runs_and_the_session_takes_the_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where = task_in(tmp_path)
    stand_in(monkeypatch, CHECKS)
    machine = Machine(alive=False, may_start=False)
    found = printed(next_wait.waited(where.checkout, SLUG, machine.server()))
    assert found["result"]["actor"] == "server"
    assert found["say"] == (
        f"{SLUG}: no board server runs on this machine (LEM_SERVE=off), so this session "
        "takes checks"
    )
    assert found["next"]["command"] == f"lem land checks {SLUG}"
    assert machine.started == 0


def test_a_server_that_does_not_live_is_started_and_one_that_never_lives_is_said(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where = task_in(tmp_path)
    stand_in(monkeypatch, CHECKS)
    machine = Machine(alive=False)
    found = printed(next_wait.waited(where.checkout, SLUG, machine.server()))
    assert "no board server runs on this machine, and none started" in found["say"]
    assert machine.started == len(machine.pauses) + 1
    assert machine.clock >= next_wait.SERVER_SECONDS


def test_a_server_that_comes_back_lets_the_wait_go_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where = task_in(tmp_path)
    stand_in(monkeypatch, CHECKS, READ)
    machine = Machine(alive=False)

    def back() -> None:
        machine.alive = True

    machine.beside = [back, lambda: written(where)]
    found = printed(next_wait.waited(where.checkout, SLUG, machine.server()))
    assert found["result"]["step"] == "read"
    assert machine.started == 1


def test_a_server_step_that_nothing_moves_goes_to_the_session_after_its_stall_time(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where = task_in(tmp_path)
    stand_in(monkeypatch, CHECKS)
    machine = Machine()
    found = printed(next_wait.waited(where.checkout, SLUG, machine.server()))
    assert found["say"] == (
        f"{SLUG}: the board server did not take the step in 10 minutes, so this session "
        "takes checks"
    )
    assert machine.clock == next_wait.STALL_SECONDS
    assert found["next"]["why"].endswith(
        "the checks as a background command; its locks refuse a second run"
    )


def test_a_run_that_holds_the_step_lock_is_no_stall(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where = task_in(tmp_path)
    stand_in(monkeypatch, CHECKS, READ)
    lock = places.task_folder(where.state, SLUG) / steps.LOCK
    holder = {"step": "checks", "pid": os.getpid(), "since": "2026-12-02T10:00:00Z"}
    lock.write_text(json.dumps(holder))
    looks = int(2 * next_wait.STALL_SECONDS / next_wait.LOOK)

    def ended() -> None:
        lock.write_text("")
        written(where)

    machine = Machine(beside=[*([lambda: None] * looks), ended])
    found = printed(next_wait.waited(where.checkout, SLUG, machine.server()))
    assert found["result"]["step"] == "read"
    assert "say" not in found
