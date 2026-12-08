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
their own, through a runner that looks every fifth of a second, not every 15 seconds; the start
number is far above any load, so that no case depends on the machine's own load.
"""

import contextlib
import fcntl
import os
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec
import psutil
import pytest

from lem.app.landing import (
    checks_gate,
    checks_place,
    checks_queue,
    checks_tellers,
    checks_wanted,
)
from lem.kernel import folders, procs
from lem.model.landing import checks_line

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

# How long a case waits for a process to reach a point, in seconds: Python starts on a machine
# other builders load (unmeasured estimate, with room).
REACH = 60.0
# How long a case watches that a run does not start: ten looks of the runner.
STILL = 2.0
RUNNER = (
    "import sys\n"
    "from lem.app.landing import checks_gate\n"
    "from lem.cli import lazy\n"
    "checks_gate.LOOK = 0.2\n"
    "sys.exit(lazy.main(sys.argv[1:]))\n"
)
# A test that says it started, then runs until the case lets it end.
TEST = 'touch "$0.started"; while [ ! -e "$0.stop" ]; do sleep 0.05; done'


def reached(found: Callable[[], object], what: str) -> None:
    """Wait until `found()` gives something true, else fail naming `what`."""
    deadline = time.monotonic() + REACH
    while not found():
        assert time.monotonic() < deadline, f"the case did not reach {what}"
        time.sleep(0.05)


@dataclass
class Machine:
    """A home of Lem with its machine's settings, a repository that uses Lem, and the runner of
    the real `lem` with a quick look."""

    home: Path
    repo: Path
    runner: Path
    environ: dict[str, str]
    runs: list[subprocess.Popen[bytes]] = field(default_factory=list)

    def lem(self, *words: str) -> list[str]:
        """The words of a real `lem` through the runner."""
        return [sys.executable, "-I", "-B", str(self.runner), *words]

    def start(self, task: str, *words: str) -> subprocess.Popen[bytes]:
        """A run of the task `task`, a process of its own."""
        run = subprocess.Popen(
            words,
            cwd=self.repo,
            env={**self.environ, "LEM_TASK": task},
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        self.runs.append(run)
        return run

    def fence(self, task: str) -> subprocess.Popen[bytes]:
        """`lem fence -- TEST` of `task`, whose test marks `task.started` and runs until
        `task.stop`."""
        mark = str(self.repo / task)
        return self.start(task, *self.lem("fence", "--", "sh", "-c", TEST, mark))

    def started(self, task: str) -> bool:
        return (self.repo / f"{task}.started").exists()

    def stop(self, task: str) -> None:
        (self.repo / f"{task}.stop").touch()

    def log(self) -> list[checks_place.Logged]:
        path = self.home / checks_place.LOG
        if not path.exists():
            return []
        lines = path.read_bytes().splitlines()
        return [msgspec.json.decode(line, type=checks_place.Logged) for line in lines]

    def held(self, *, test: bool = True) -> int:
        folder = checks_place.folder_of(self.home, test=test)
        return len(checks_place.holders(folder))


@pytest.fixture
def machine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Machine]:
    config = tmp_path / "config"
    environ = {**os.environ, "XDG_CONFIG_HOME": str(config)}
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config))
    home = folders.home_for_writing(environ)
    (home / "machine.toml").write_text("[load]\nstart = 100000\nslots = 2\n")
    repo = tmp_path / "shop"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / ".lem").mkdir()
    runner = tmp_path / "runner.py"
    runner.write_text(RUNNER)
    made = Machine(home=home, repo=repo, runner=runner, environ=environ)
    try:
        yield made
    finally:
        for run in made.runs:
            with contextlib.suppress(psutil.NoSuchProcess):
                for child in psutil.Process(run.pid).children(recursive=True):
                    child.kill()
            run.kill()
            run.wait(timeout=REACH)
            if run.stderr is not None:
                run.stderr.close()
        for name in ("one", "two", "three"):
            made.stop(name)


def never_past(log: list[checks_place.Logged], places: int) -> None:
    """Each line of the log holds no more places than there are."""
    assert log
    assert all(line.held <= places for line in log), log


def test_three_runs_with_two_places_start_two_and_the_third_when_one_ends(
    machine: Machine,
) -> None:
    for task in ("one", "two", "three"):
        machine.fence(task)
    reached(
        lambda: sum(map(machine.started, ("one", "two", "three"))) == 2,
        "two started runs",
    )
    time.sleep(STILL)
    first = [task for task in ("one", "two", "three") if machine.started(task)]
    waiting = next(task for task in ("one", "two", "three") if task not in first)
    assert len(first) == 2
    assert not machine.started(waiting)
    assert machine.held() == 2
    machine.stop(first[0])
    reached(lambda: machine.started(waiting), "the third run's start")
    for task in (first[1], waiting):
        machine.stop(task)
    for run in machine.runs:
        assert run.wait(timeout=REACH) == 0
    assert machine.held() == 0
    log = machine.log()
    never_past(log, 2)
    assert [line.act for line in log].count("take") == 3
    assert [line.act for line in log].count("free") == 3
    assert {line.kind for line in log} == {"test"}
    assert {line.task for line in log} == {"one", "two", "three"}
    assert {line.places for line in log} == {2}


# Criterion 2 of `docs/plans/2026-12-08-test-runs-do-not-wait-behind-landings.md`: the test runs
# have their own places, as many as `load.slots`, apart from the landings' places.
THIRD_SAYS = (
    "lem fence: waits for one of the 2 test runs to end; lem settings set load.slots N "
    "--machine changes the count on this computer only; it starts by itself when one ends; no "
    "run waits before this one"
)


def test_two_test_runs_start_while_two_landings_run_and_a_third_says_why_it_waits(
    machine: Machine,
) -> None:
    landings = machine.home / "places"
    landings.mkdir(parents=True)
    # Two landings of other processes hold both the landings' places; their files name no
    # process above the runs.
    with (
        (landings / "1.lock").open("a+") as first,
        (landings / "2.lock").open("a+") as second,
    ):
        fcntl.flock(first, fcntl.LOCK_EX)
        fcntl.flock(second, fcntl.LOCK_EX)
        runs = {task: machine.fence(task) for task in ("one", "two", "three")}
        reached(
            lambda: sum(map(machine.started, ("one", "two", "three"))) == 2,
            "two started test runs beside two landings",
        )
        time.sleep(STILL)
        going = [task for task in ("one", "two", "three") if machine.started(task)]
        waiting = next(task for task in ("one", "two", "three") if task not in going)
        assert not machine.started(waiting)
        assert (machine.held(test=True), machine.held(test=False)) == (2, 2)
        machine.stop(going[0])
        reached(lambda: machine.started(waiting), "the third test run's start")
        for task in (going[1], waiting):
            machine.stop(task)
        for run in runs.values():
            assert run.wait(timeout=REACH) == 0
        assert machine.held(test=False) == 2
    stderr = runs[waiting].stderr
    assert stderr is not None
    assert THIRD_SAYS in stderr.read().decode().splitlines()
    log = machine.log()
    never_past(log, 2)
    assert {line.kind for line in log} == {"test"}


def test_a_killed_holder_frees_its_place_at_once_and_its_test_runs_on(
    machine: Machine,
) -> None:
    runs = {task: machine.fence(task) for task in ("one", "two", "three")}
    reached(
        lambda: sum(map(machine.started, ("one", "two", "three"))) == 2,
        "two started runs",
    )
    first = next(task for task in ("one", "two", "three") if machine.started(task))
    waiting = next(
        task for task in ("one", "two", "three") if not machine.started(task)
    )
    fence = psutil.Process(runs[first].pid)
    [test] = fence.children()
    os.kill(fence.pid, signal.SIGKILL)
    runs[first].wait(timeout=REACH)
    # The place goes with its one holder; the test the killed fence started runs on, outside
    # the count, which is the cost of a holder of one process.
    reached(lambda: machine.started(waiting), "the third run's start after the kill")
    assert test.is_running()
    test.kill()
    for task in ("one", "two", "three"):
        machine.stop(task)
    never_past(machine.log(), 2)


@pytest.mark.parametrize(
    "nested",
    [("serial", "fence"), ("fence", "serial")],
    ids=["lem serial -- lem fence", "lem fence -- lem serial"],
)
def test_a_lem_serial_and_a_lem_fence_inside_each_other_hold_one_place(
    machine: Machine, nested: tuple[str, str]
) -> None:
    (machine.home / "machine.toml").write_text("[load]\nstart = 100000\nslots = 1\n")
    outer, inner = nested
    mark = str(machine.repo / "one")
    words = [
        *machine.lem(outer, "--"),
        *machine.lem(inner, "--", "sh", "-c", TEST, mark),
    ]
    run = machine.start("one", *words)
    reached(lambda: machine.started("one"), "the nested run's start")
    assert machine.held() == 1
    machine.stop("one")
    assert run.wait(timeout=REACH) == 0
    log = machine.log()
    assert [(line.act, line.held) for line in log] == [("take", 1), ("free", 0)]


# A child that Python starts closes every descriptor but its standard three, and a worker sits
# two levels under the holder: each finds the holder among the processes above it.
CHILD = "import subprocess, sys\nsubprocess.run(sys.argv[1:], check=True)\n"


@pytest.mark.parametrize("levels", [1, 2], ids=["close_fds child", "two levels down"])
def test_a_child_with_close_fds_and_a_worker_two_levels_down_hold_no_second_place(
    machine: Machine, levels: int
) -> None:
    (machine.home / "machine.toml").write_text("[load]\nstart = 100000\nslots = 1\n")
    child = machine.repo.parent / "child.py"
    child.write_text(CHILD)
    mark = str(machine.repo / "one")
    serial = machine.lem("serial", "--", "sh", "-c", TEST, mark)
    inner = [sys.executable, "-I", "-B", str(child), *serial]
    if levels == 2:
        inner = [sys.executable, "-I", "-B", str(child), *inner]
    run = machine.start("one", *machine.lem("fence", "--", *inner))
    reached(lambda: machine.started("one"), "the worker's start")
    assert machine.held() == 1
    machine.stop("one")
    assert run.wait(timeout=REACH) == 0
    assert [(line.act, line.held) for line in machine.log()] == [
        ("take", 1),
        ("free", 0),
    ]


def test_a_take_counts_the_test_runs_of_the_repository_that_hold_no_place(
    machine: Machine,
) -> None:
    (machine.repo / ".lem" / "settings.toml").write_text(
        '[checks]\ntests = ["sleep"]\n'
    )
    outside = subprocess.Popen(["sleep", "600"], cwd=machine.repo)
    try:
        run = machine.fence("one")
        reached(lambda: machine.started("one"), "the fence's start")
        machine.stop("one")
        assert run.wait(timeout=REACH) == 0
    finally:
        outside.kill()
        outside.wait(timeout=REACH)
    take, free = machine.log()
    # The fence's own `sleep 0.05` runs under its holder, so only the other one counts.
    assert (take.act, take.outside, free.act, free.outside) == ("take", 1, "free", 0)


def test_each_line_holds_the_count_in_force_at_its_moment(machine: Machine) -> None:
    gate = checks_gate.Gate(
        slug="gift-note", repo=machine.repo, teller=checks_tellers.Spoken()
    )
    try:
        gate.passed()
        (machine.home / "machine.toml").write_text(
            "[load]\nstart = 100000\nslots = 1\n"
        )
    finally:
        gate.freed()
    assert [(line.act, line.places) for line in machine.log()] == [
        ("take", 2),
        ("free", 1),
    ]


def test_a_landings_serial_command_runs_in_the_landings_place(machine: Machine) -> None:
    (machine.home / "machine.toml").write_text("[load]\nstart = 100000\nslots = 1\n")
    gate = checks_gate.Gate(
        slug="gift-note", repo=machine.repo, teller=checks_tellers.Spoken()
    )
    try:
        assert gate.passed() is False
        assert gate.place is not None
        argv = machine.lem("serial", "--", "sh", "-c", "exit 0")
        serial = procs.start_group(argv, machine.repo, os.environ, subprocess.DEVNULL)
        assert serial.wait(timeout=REACH) == 0
    finally:
        gate.freed()
    log = machine.log()
    assert [(line.act, line.kind) for line in log] == [
        ("take", "landing"),
        ("free", "landing"),
    ]


def test_a_test_run_is_behind_no_landing_that_waits_longer_for_its_place(
    machine: Machine,
) -> None:
    (machine.home / "machine.toml").write_text("[load]\nstart = 100000\nslots = 1\n")
    folder = machine.home / checks_place.FOLDER
    folder.mkdir()
    holder = (folder / "1.lock").open("a+")
    fcntl.flock(holder, fcntl.LOCK_EX)
    line = machine.home / checks_gate.LINE
    now = time.time()
    landing = checks_line.Entry(task="gift-note", repo=str(machine.repo), since=now)
    test = checks_line.Entry(
        task="export-notes", repo=str(machine.repo), since=now + 60, test=True
    )
    waits = (
        checks_queue.joined(line, landing, 94001),
        checks_queue.joined(line, test, 94002),
    )
    try:
        landings = checks_place.room(machine.home, 1, test=False)
        held = checks_wanted.seen(line, waits[0], (3.0, 100000.0), landings).look
        assert (held.reason, held.held) == ("place", 1)
        tests = checks_place.room(machine.home, 1, test=True)
        assert checks_wanted.seen(line, waits[1], (3.0, 100000.0), tests).look.go
    finally:
        holder.close()
        for own in waits:
            checks_queue.leave(own)


def test_with_no_count_a_run_takes_no_place_and_writes_no_line(
    machine: Machine,
) -> None:
    (machine.home / "machine.toml").write_text("[load]\nstart = 100000\nslots = 0\n")
    for task in ("one", "two", "three"):
        machine.fence(task)
    reached(
        lambda: all(map(machine.started, ("one", "two", "three"))),
        "three runs at once",
    )
    for task in ("one", "two", "three"):
        machine.stop(task)
    for run in machine.runs:
        assert run.wait(timeout=REACH) == 0
    assert not (machine.home / checks_place.FOLDER).exists()
    assert machine.log() == []


ASKS = (
    "import sys\n"
    "from pathlib import Path\n"
    "from lem.app.landing import checks_place\n"
    "home = Path(sys.argv[1])\n"
    "print(checks_place.inside(home, home / 'load.lock'))\n"
)


def asked(home: Path) -> str:
    """What a child of this process says: whether it runs inside a holder of `home`."""
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", ASKS, str(home)],
        capture_output=True,
        text=True,
        check=True,
        timeout=REACH,
    )
    return ran.stdout.strip()


def test_a_child_is_inside_a_held_place_of_its_parent_and_of_no_other(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    (home / checks_place.FOLDER).mkdir(parents=True)
    path = home / checks_place.FOLDER / "1.lock"
    ended = subprocess.Popen(["true"])
    ended.wait()
    with path.open("a+") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.write(str(os.getpid()))
        stream.flush()
        assert asked(home) == "True"
        assert asked(tmp_path / "other") == "False"
        stream.seek(0)
        stream.truncate()
        stream.write(str(ended.pid))
        stream.flush()
        assert asked(home) == "False"
    path.write_text(str(os.getpid()))
    assert asked(home) == "False"
