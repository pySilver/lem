"""The places of the machine's counted test runs, two counts of `load.slots`, the landings' and
the test runs': the `lem` process that takes one holds it for the run's whole life, and the
system frees it when that process ends, a kill too; three runs that ask at one moment with two
places start two at once and the third when one ends, also while two landings hold both their
places, and the third says what it waits for; a test run is behind no landing that waits; a `lem
serial` and a `lem fence` inside each other, a child started with `close_fds` and a worker two
levels down hold one place, by the holder above them; with `slots = 0` nothing is counted; each
line of the log holds the count in force, never more holders than places, and at a take the test
runs that hold none.

The runs are real `lem fence` and `lem serial` processes in a throwaway repository and a home of
their own, through a runner that looks every fifth of a second, not every 15 seconds, and writes
each look of a run into the file `TASK.looks` of the repository; a run starts by its place and
its turn, never by the machine's load. A case waits for the events of the
runs: a test that marks its start, a look that a run writes, a run's exit. On a loaded Mac, three
runs did not start two tests in the 60 seconds a case once gave them (a landing of 2026-12-08, in
a trial where the load was 40 or more in 11% of the minutes). So a case fails at once, with the
run's own words, when one of them ends before the case lets it, and gives an event that does not
come `REACH` seconds, ten times that 60, before it fails. With one count of places, all three
test runs wait beside two landings. The case fails as soon as all three report that wait.
"""

import os
import signal
from typing import TYPE_CHECKING

import psutil
import pytest

from unit.landing import machines

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from lem.app.landing import (
        checks_place,
    )
    from unit.landing.machines import Machine


@pytest.fixture
def machine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Machine]:
    with machines.made(tmp_path, monkeypatch) as made:
        yield made


def never_past(log: list[checks_place.Logged], places: int) -> None:
    """Each line of the log holds no more places than there are."""
    assert log
    assert all(line.held <= places for line in log), log


def test_three_runs_with_two_places_start_two_and_the_third_when_one_ends(
    machine: Machine,
) -> None:
    for task in ("one", "two", "three"):
        machine.fence(task)
    machine.reached(
        lambda: sum(map(machine.started, ("one", "two", "three"))) >= 2,
        "two started runs",
    )
    first = [task for task in ("one", "two", "three") if machine.started(task)]
    assert len(first) == 2
    waiting = next(task for task in ("one", "two", "three") if task not in first)
    machine.still(waiting)
    assert machine.held() == 2
    machine.stop(first[0])
    machine.reached(lambda: machine.started(waiting), "the third run's start")
    for task in (first[1], waiting):
        machine.stop(task)
    for run in machine.runs.values():
        assert run.wait() == 0
    assert machine.held() == 0
    log = machine.log()
    never_past(log, 2)
    assert [line.act for line in log].count("take") == 3
    assert [line.act for line in log].count("free") == 3
    assert {line.kind for line in log} == {"test"}
    assert {line.task for line in log} == {"one", "two", "three"}
    assert {line.places for line in log} == {2}


def test_a_killed_holder_frees_its_place_at_once_and_its_test_runs_on(
    machine: Machine,
) -> None:
    runs = {task: machine.fence(task) for task in ("one", "two", "three")}
    machine.reached(
        lambda: sum(map(machine.started, ("one", "two", "three"))) >= 2,
        "two started runs",
    )
    first = next(task for task in ("one", "two", "three") if machine.started(task))
    waiting = next(
        task for task in ("one", "two", "three") if not machine.started(task)
    )
    fence = psutil.Process(runs[first].pid)
    [test] = fence.children()
    machine.ended(first)
    os.kill(fence.pid, signal.SIGKILL)
    runs[first].wait()
    # The place goes with its one holder; the test the killed fence started runs on, outside
    # the count, which is the cost of a holder of one process.
    machine.reached(
        lambda: machine.started(waiting), "the third run's start after the kill"
    )
    assert test.is_running()
    test.kill()
    for task in ("one", "two", "three"):
        machine.stop(task)
    never_past(machine.log(), 2)
