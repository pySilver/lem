"""The time limit of a test run that an agent starts (the plan
`2026-12-10-hung-test-run-frees-its-place`, criteria 1 to 5): past it, `lem fence` and `lem
serial` stop the command and every process of its group, say so on standard error, exit with
124 and free their place, so the run that waits in the line takes it and the board's read of the
line finds no run that waits; a run under Lem's own checks, or inside a run that holds a place,
has no limit of its own.

The runs are real `lem` processes on the machine of `test_places.py` (`machines.py`), whose
runner also sets the limit of each run from its environment (`LIMIT_KEY`, a few seconds for a
run that hangs and longer than any case for the others), and, for a run whose environment names
a clock file (`CLOCK_KEY`), starts the limit's wait only once that file exists: a case writes it
after it read what holds before the limit, so that no start speed decides the order of its
events.
"""

import shlex
import sys
from typing import TYPE_CHECKING

import psutil
import pytest

from lem.app.landing import (
    checks_gate,
    checks_group,
    checks_lender,
    checks_output,
    checks_queue,
    checks_tellers,
)
from unit.landing import machines
from unit.landing.machines import REACH, TEST, Machine

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

# The mark of Lem's own runs (`procs.MARK`), by its literal name, so that a case starts on a Lem
# that has no mark and fails there at its own assertion.
OWN_RUN = "LEM_OWN_RUN"
LIMIT_KEY = "LEM_CASE_LIMIT"
CLOCK_KEY = "LEM_CASE_CLOCK"
# The limit of a run that hangs, in seconds: a few, never under one.
SHORT = 2.0
# The limit of every other run: longer than a case may take.
LONG = 2 * REACH
# A command that runs past the short limit, then exits with its own code.
PAST = f"sleep {SHORT + 4:g}; exit 7"
# The runner's patch: the limit of the run's environment, and the limit's wait that starts once
# the run's clock file exists; the wait's other arguments pass on as they come, so that the
# patch runs on a Lem whose wait takes the process alone.
LIMITED = (
    "import os, time\n"
    "from lem.app.landing import checks_group\n"
    f"checks_group.LIMIT = float(os.environ['{LIMIT_KEY}'])\n"
    "waited = checks_group.waited\n"
    "def clocked(proc, *args):\n"
    f"    clock = os.environ.get('{CLOCK_KEY}')\n"
    "    while clock and not os.path.exists(clock) and proc.poll() is None:\n"
    "        time.sleep(0.05)\n"
    "    return waited(proc, *args)\n"
    "checks_group.waited = clocked\n"
)
# A worker that ignores a term, writes its process id into the file it is given, and waits for
# an answer that never comes.
WORKER = (
    "import os, signal, sys, time\n"
    "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
    "with open(sys.argv[1] + '.tmp', 'w') as stream:\n"
    "    stream.write(str(os.getpid()))\n"
    "os.rename(sys.argv[1] + '.tmp', sys.argv[1])\n"
    "while True:\n"
    "    time.sleep(1)\n"
)
# The words of criteria 2 and 3, with the limit of 30 minutes.
FENCE_SAYS = (
    "lem fence: the test ran past its time limit of 30 minutes, so Lem stopped it"
)
SERIAL_SAYS = (
    "lem serial: the test ran past its time limit of 30 minutes, so Lem stopped it"
)


@pytest.fixture
def machine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Machine]:
    """The machine of `machines.made`, its runner with the limit's patch, and its runs started
    as an agent starts them: with no mark of Lem's own checks, and a long limit unless a case
    gives a short one."""
    runner = machines.LOOKED + LIMITED + machines.EXIT
    monkeypatch.setenv(LIMIT_KEY, str(LONG))
    monkeypatch.delenv(OWN_RUN, raising=False)
    with machines.made(tmp_path, monkeypatch, runner) as made:
        for key in (OWN_RUN, checks_lender.MARK):
            made.environ.pop(key, None)
        made.environ[LIMIT_KEY] = str(LONG)
        try:
            yield made
        finally:
            for found in made.repo.glob("*.worker"):
                gone(int(found.read_text()), kill=True)


def gone(pid: int, *, kill: bool = False) -> bool:
    """Whether the process `pid` no longer runs (a zombie runs no more); `kill` kills it first
    when it does."""
    try:
        process = psutil.Process(pid)
        if kill:
            process.kill()
        return process.status() == psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return True


def short(clock: Path | None = None) -> dict[str, str]:
    """The environment of a run that hangs: the short limit, from the moment `clock` exists
    when it is given."""
    extra = {LIMIT_KEY: str(SHORT)}
    if clock is not None:
        extra[CLOCK_KEY] = str(clock)
    return extra


def said(machine: Machine, key: str) -> tuple[int, list[str]]:
    """The exit of the run `key`, which the case lets end, and the lines of its standard
    error."""
    machine.ended(key)
    run = machine.runs[key]
    _, errors = run.communicate(timeout=REACH)
    return run.returncode, errors.decode().splitlines()


def line_waits(machine: Machine) -> bool | None:
    """The read of the board's queue duty: whether a run waits in the machine's line."""
    home = machine.home
    return checks_queue.waits(
        home / checks_gate.LINE, home / checks_gate.LOCK, checks_queue.Patience()
    )


def test_a_run_past_its_limit_stops_with_every_process_and_frees_its_place(
    machine: Machine,
) -> None:
    # Criterion 1: a fence whose shell line waits on a worker that ignores a term, beside a
    # `lem serial` whose command is such a worker.
    worker = machine.repo.parent / "worker.py"
    worker.write_text(WORKER)
    python = [sys.executable, "-I", "-B", str(worker)]
    pids = machine.repo / "one.worker", machine.repo / "two.worker"
    clock = machine.repo / "clock"
    line = f"{shlex.join([*python, str(pids[0])])} & wait"
    machine.start("one", *machine.lem("fence", "--", line), extra=short(clock))
    # The serial starts after the fence: two `lem` processes that make a repository's state
    # folder at one moment can refuse `old-state` (`folders.marked`).
    machine.reached(pids[0].exists, "the fence's worker")
    serial = machine.lem("serial", "--", *python, str(pids[1]))
    machine.start("two", *serial, extra=short(clock))
    machine.reached(pids[1].exists, "the serial's worker")
    assert machine.held() == 2
    clock.touch()
    codes = [said(machine, key)[0] for key in ("one", "two")]
    assert codes == [checks_group.LIMITED] * 2
    assert all(gone(int(path.read_text())) for path in pids)
    assert machine.held() == 0
    frees = [line.task for line in machine.log() if line.act == "free"]
    assert sorted(frees) == ["one", "two"]
    # The next test run on the machine starts.
    machine.fence("three")
    machine.reached(lambda: machine.started("three"), "the next run's start")
    machine.stop("three")
    assert machine.runs["three"].wait() == 0


def test_a_fence_past_its_limit_stops_the_worker_of_a_serial_inside_it(
    machine: Machine,
) -> None:
    # Criterion 1, with a `lem serial` nested in the fence: the serial holds its worker, which
    # ignores a term, in a session of its own, so only a stop that waits for the fence's whole
    # group lets the serial end that session before the kill.
    worker = machine.repo.parent / "worker.py"
    worker.write_text(WORKER)
    pid = machine.repo / "one.worker"
    clock = machine.repo / "clock"
    serial = machine.lem(
        "serial", "--", sys.executable, "-I", "-B", str(worker), str(pid)
    )
    machine.start("one", *machine.lem("fence", "--", *serial), extra=short(clock))
    machine.reached(pid.exists, "the nested serial's worker")
    clock.touch()
    code, _ = said(machine, "one")
    assert code == checks_group.LIMITED
    assert gone(int(pid.read_text()))
    assert machine.held() == 0


def test_a_fence_past_its_limit_says_so_and_exits_with_124(machine: Machine) -> None:
    # Criterion 2.
    assert checks_group.limit_line("lem fence", checks_group.LIMIT) == FENCE_SAYS
    mark = str(machine.repo / "one")
    machine.start(
        "one", *machine.lem("fence", "--", "sh", "-c", TEST, mark), extra=short()
    )
    code, lines = said(machine, "one")
    assert code == checks_group.LIMITED
    assert lines[-1] == checks_group.limit_line("lem fence", SHORT)
    assert lines[-1].endswith("time limit of 2 seconds, so Lem stopped it")
    assert machine.held() == 0


def test_a_serial_past_its_limit_says_so_with_its_name_and_exits_with_124(
    machine: Machine,
) -> None:
    # Criterion 3: a `lem serial` that the agent starts alone.
    assert checks_group.limit_line("lem serial", checks_group.LIMIT) == SERIAL_SAYS
    mark = str(machine.repo / "one")
    words = machine.lem("serial", "--", "sh", "-c", TEST, mark)
    machine.start("one", *words, extra=short())
    code, lines = said(machine, "one")
    assert code == checks_group.LIMITED
    assert lines[-1] == checks_group.limit_line("lem serial", SHORT)
    assert machine.held() == 0


def test_a_landings_serial_step_runs_past_the_limit_with_no_places(
    machine: Machine, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Criterion 4, on a machine that counts no places: the serial step that a landing starts,
    # as `checks_run.serial_of` starts it, runs to its end, while the same command of an agent's
    # `lem serial` stops at the limit.
    (machine.home / "machine.toml").write_text("[load]\nstart = 100000\nslots = 0\n")
    monkeypatch.setenv(LIMIT_KEY, str(SHORT))
    mark = machine.repo / "agent"
    agents = machine.lem("serial", "--", f'touch "{mark}.started"; {PAST}')
    machine.start("agent", *agents, extra=short())
    # Two `lem` processes that make a repository's state folder at one moment can refuse
    # `old-state` (`folders.marked`), so the landing's run starts after the agent's.
    machine.reached(lambda: machine.started("agent"), "the agent's serial's start")
    argv = machine.lem("--repo", str(machine.repo), "serial", "--", PAST)
    code, output = checks_output.ended(argv, machine.repo, 7.0)
    assert (code, b"time limit" in output) == (7, False), output
    agent_code, agent_lines = said(machine, "agent")
    assert agent_code == checks_group.LIMITED
    assert agent_lines[-1] == checks_group.limit_line("lem serial", SHORT)


def test_a_fence_inside_a_held_place_runs_past_the_limit(machine: Machine) -> None:
    # Criterion 4, inside a run that holds a place: this process holds a landing's place, so a
    # `lem fence` it starts takes no place and no limit of its own; a fence it started before it
    # held the place has the limit.
    (machine.home / "machine.toml").write_text("[load]\nstart = 100000\nslots = 1\n")
    mark = machine.repo / "agent"
    agents = f'touch "{mark}.started"; {PAST}'
    machine.start("agent", *machine.lem("fence", "--", agents), extra=short())
    machine.reached(lambda: machine.started("agent"), "the agent's fence's start")
    gate = checks_gate.Gate(
        slug="gift-note", repo=machine.repo, teller=checks_tellers.Spoken()
    )
    try:
        gate.passed()
        assert gate.place is not None
        machine.start("inner", *machine.lem("fence", "--", PAST), extra=short())
        inner_code, inner_lines = said(machine, "inner")
    finally:
        gate.freed()
    assert inner_code == 7
    assert not [line for line in inner_lines if "time limit" in line], inner_lines
    agent_code, agent_lines = said(machine, "agent")
    assert agent_code == checks_group.LIMITED
    assert agent_lines[-1] == checks_group.limit_line("lem fence", SHORT)


def test_a_queued_task_waits_behind_hung_runs_no_longer_than_their_limit(
    machine: Machine,
) -> None:
    # Criterion 5: two hung runs of task A hold both places; a run of task B waits in the line,
    # so the board's read finds a run that waits; at A's limit both stop, B takes a place and
    # leaves the line.
    clock = machine.repo / "clock"
    for key in ("a1", "a2"):
        mark = str(machine.repo / key)
        words = machine.lem("fence", "--", "sh", "-c", TEST, mark)
        machine.start("task-a", *words, key=key, extra=short(clock))
    machine.reached(
        lambda: machine.started("a1") and machine.started("a2"), "A's two starts"
    )
    assert machine.held() == 2
    b_mark = str(machine.repo / "b")
    machine.start(
        "task-b", *machine.lem("fence", "--", "sh", "-c", TEST, b_mark), key="b"
    )
    machine.reached(lambda: "wait" in machine.looks("task-b"), "B's wait in the line")
    assert line_waits(machine) is True
    clock.touch()
    codes = [said(machine, key)[0] for key in ("a1", "a2")]
    assert codes == [checks_group.LIMITED] * 2
    machine.reached(lambda: machine.started("b"), "B's start")
    assert line_waits(machine) is False
    acts = [(line.act, line.task) for line in machine.log()]
    frees = [at for at, act in enumerate(acts) if act == ("free", "task-a")]
    assert len(frees) == 2
    assert acts.index(("take", "task-b")) > frees[0]
    machine.stop("b")
    assert machine.runs["b"].wait() == 0
