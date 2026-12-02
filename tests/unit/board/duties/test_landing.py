"""The board server's duty for the fixed steps of a landing (`board/duties/landing.py`): for a task
`ready` or `landing` it starts one process of `lem serve take SLUG` and does not wait for it, with
agterm answering nothing; whatever the ticks, one process runs for a task at a time, and one looks
at each revision of its record; a process that failed waits the retry for the same revision; a
held step lock (a session's step, or a run of the server before a restart) starts none; a task
with a hold, a builder at work, or no landing that prepares gets none. The process is a stand-in
here; `unit.landing.test_server_step` runs what it runs, and the journeys run it on real git
(`journeys.test_server_steps`)."""

import json
import os
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.board.duties import landing as duty_landing
from lem.board.duties.memory import RETRY, Kept
from lem.records.holds import Blocked, Parked
from lem.records.landing.record import Landing
from lem.records.work import Span
from lem.store import places, steps, tasks
from unit.board.duties.world import duty_of
from unit.sessions.terminal import with_caller
from unit.sessions.world import SLUG, here_of

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.records.record import Record

LATER = MOMENT + timedelta(minutes=1)
TICK = timedelta(seconds=20)


@dataclass
class Child:
    """A process of the stand-in: its exit once it ended."""

    code: int | None = None

    def poll(self) -> int | None:
        return self.code


@dataclass
class Spawns:
    """Each process the duty started, by task, with its stand-in."""

    started: list[str]
    children: list[Child]

    def end(self, code: int = 0) -> None:
        """The last process ends with `code`."""
        self.children[-1].code = code


def spawned(monkeypatch: pytest.MonkeyPatch) -> Spawns:
    """The start of `lem serve take` as a stand-in that records each task."""
    found = Spawns(started=[], children=[])

    def spawn(checkout: Path, slug: str) -> Child:
        child = Child()
        found.started.append(slug)
        found.children.append(child)
        return child

    monkeypatch.setattr(duty_landing, "spawned", spawn)
    return found


def ready(
    here: Here, slug: str = SLUG, fields: dict[str, object] | None = None
) -> Record:
    """A task `ready` on record, with the task's `fields`."""
    return tasks.create(
        here.where.state, record(slug, **{"status": "ready", **(fields or {})})
    )


def written(here: Here, slug: str = SLUG) -> None:
    """A write of the task's record that changes nothing else: its revision moves."""
    current = tasks.read(here.where.state, slug)
    tasks.update(here.where.state, slug, lambda one: one, current.revision)


def ticked(here: Here, kept: Kept, moment: datetime) -> None:
    duty_landing.tick(duty_of(here, moment, kept))


def test_a_ready_task_gets_one_process_with_agterm_answering_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    terminal = with_caller()
    terminal.unreadable = "agterm did not answer"
    here = here_of(tmp_path, terminal)
    ready(here)
    spawns = spawned(monkeypatch)
    ticked(here, Kept(), LATER)
    assert spawns.started == [SLUG]
    assert terminal.told == []


def test_one_process_runs_for_a_task_whatever_the_ticks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    ready(here)
    spawns = spawned(monkeypatch)
    kept = Kept()
    for at in range(5):
        ticked(here, kept, LATER + at * TICK)
    assert spawns.started == [SLUG]
    written(here)
    ticked(here, kept, LATER + 5 * TICK)
    assert spawns.started == [SLUG]


def test_a_process_that_found_nothing_starts_none_again_until_the_record_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    ready(here)
    spawns = spawned(monkeypatch)
    kept = Kept()
    ticked(here, kept, LATER)
    spawns.end(0)
    for at in range(1, 30):
        ticked(here, kept, LATER + at * TICK)
    assert spawns.started == [SLUG]
    written(here)
    ticked(here, kept, LATER + 30 * TICK)
    assert spawns.started == [SLUG, SLUG]


def test_a_process_that_failed_waits_the_retry_for_the_same_revision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    here = here_of(tmp_path)
    ready(here)
    spawns = spawned(monkeypatch)
    kept = Kept()
    ticked(here, kept, LATER)
    spawns.end(1)
    ticked(here, kept, LATER + TICK)
    ticked(here, kept, LATER + 2 * TICK)
    assert spawns.started == [SLUG]
    said = capsys.readouterr().err
    assert said.count(f"`lem serve take {SLUG}` ended with exit 1") == 1
    ticked(here, kept, LATER + TICK + RETRY)
    assert spawns.started == [SLUG, SLUG]


def test_a_failed_process_and_a_new_revision_look_again_at_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    ready(here)
    spawns = spawned(monkeypatch)
    kept = Kept()
    ticked(here, kept, LATER)
    spawns.end(1)
    written(here)
    ticked(here, kept, LATER + TICK)
    assert spawns.started == [SLUG, SLUG]


def hold_lock(here: Here, slug: str = SLUG, step: str = "checks") -> None:
    """The task's step lock file naming a live holder (this process): a run that a session or
    the server before a restart started."""
    path = places.task_folder(here.where.state, slug) / steps.LOCK
    holder = {"step": step, "pid": os.getpid(), "since": "2026-12-02T10:00:00Z"}
    path.write_text(json.dumps(holder))


def test_a_restart_during_a_check_run_starts_no_second_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    tasks.create(
        here.where.state,
        replace(record(SLUG, status="landing"), landing=Landing()),
    )
    hold_lock(here)
    spawns = spawned(monkeypatch)
    ticked(here, Kept(), LATER)
    ticked(here, Kept(), LATER + TICK)
    assert spawns.started == []


def test_a_step_lock_of_a_process_that_ended_starts_a_look(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    ready(here)
    path = places.task_folder(here.where.state, SLUG) / steps.LOCK
    path.write_text(
        json.dumps({"step": "checks", "pid": 999_999, "since": "2026-12-02T10:00:00Z"})
    )
    spawns = spawned(monkeypatch)
    ticked(here, Kept(), LATER)
    assert spawns.started == [SLUG]


@pytest.mark.parametrize(
    "fields",
    [
        {"hold": Parked(since=MOMENT, words="the owner holds it")},
        {"hold": Blocked(why="no checks", fix="add them", since=MOMENT)},
        {"spans": (Span(name="builder", job="the repair", start=MOMENT),)},
        {"status": "building"},
        {"status": "open"},
        {"status": "landed"},
    ],
    ids=["parked", "blocked", "a builder at work", "building", "open", "landed"],
)
def test_a_task_whose_steps_are_not_the_servers_gets_no_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fields: dict[str, object]
) -> None:
    here = here_of(tmp_path)
    ready(here, fields=fields)
    spawns = spawned(monkeypatch)
    ticked(here, Kept(), LATER)
    assert spawns.started == []


def test_each_task_gets_its_own_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    ready(here, "a-task")
    ready(here, "b-task")
    spawns = spawned(monkeypatch)
    ticked(here, Kept(), LATER)
    assert sorted(spawns.started) == ["a-task", "b-task"]
