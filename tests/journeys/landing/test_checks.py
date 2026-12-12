"""The checks and the polish pass on a real repository: a fast-track task of the walking skeleton
(`tests/journeys/test_skeleton.py`) taken to the step `checks`, then each path the step
`land-checks` proves (`landing.md` E and F; `tests/lem-serial.sh` on `main`).

Every `lem` runs in this process through the tree (`lem.cli.lazy.main`), with the skeleton's
ports, but where a stop needs a process of its own: then a runner script binds the same ports
in a child, and the test ends it in a `finally`. The machine has 2 places of each kind, so that
no case waits at the gate it does not test (`tests/journeys/conftest.py`).
"""

import fcntl
import json
import os
import select
import signal
import subprocess
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from msgspec.structs import replace

from fakes.repo import run_git
from journeys.test_skeleton import (
    CRITERIA,
    NO_TEST,
    SLUG,
    Killed,
    World,
    lem,
    made,
    upto,
)
from lem.app.landing import (
    checks_criteria,
    checks_gate,
    checks_judge,
    checks_lender,
    checks_output,
    checks_place,
    checks_red_places,
    checks_run,
    checks_verdict,
    frame,
    pr_checks,
)
from lem.board.views.activity import tell_checks
from lem.board.views.timeline import drawn as timeline_drawn
from lem.board.views.timeline import frame as timeline_frame
from lem.board.views.timeline.shapes import Held
from lem.cli import lazy
from lem.kernel import clock, folders, locks
from lem.model.criteria import digest, read
from lem.model.landing import checks_said
from lem.records.criterion import CriterionTest
from lem.records.journal.landing import CheckEnd
from lem.records.work import Plan
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import IO

    from lem.records.base import Moment
    from lem.records.landing.checks import CriterionCheck, Outcome
    from lem.records.record import Record
    from lem.records.red import Red

type Envelope = dict[str, Any]
TESTS = Path(__file__).resolve().parents[2]
# How long a case waits for a child to reach a point, in seconds: a child starts Python, git
# and a command on a machine other builders load (unmeasured estimate, with room).
REACH = 60.0


def machine(slots: int) -> Path:
    """This machine's count of places of each kind, in the test's own home, which it gives."""
    home = folders.home_for_writing(os.environ)
    (home / "machine.toml").write_text(f"[load]\nslots = {slots}\n")
    return home


def settings(world: World, commands: str, serial: str = "[]") -> None:
    """The main checkout's checks, as the main checkout's file says them now."""
    path = world.checkout / ".lem" / "settings.toml"
    head = path.read_text().split("[checks]")[0]
    path.write_text(f"{head}[checks]\ncommands = {commands}\nserial = {serial}\n")


@pytest.fixture
def world(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> World:
    """The skeleton's task, up to the step `checks`, on a machine with 2 places of each kind
    (`tests/journeys/conftest.py`); a case that tests the gate sets its own count."""
    made_world = made(tmp_path, monkeypatch)
    upto(capsys, made_world, "checks")
    return made_world


def checks(capsys: pytest.CaptureFixture[str], world: World, *words: str) -> Envelope:
    """`lem land checks SLUG WORDS` in the main checkout."""
    return lem(capsys, world.checkout, "land", "checks", SLUG, *words)


def due(capsys: pytest.CaptureFixture[str], world: World) -> str:
    """The step `lem land next` names."""
    return str(lem(capsys, world.checkout, "land", "next", SLUG)["result"]["step"])


def record_of(world: World) -> Envelope:
    """The task's record, as its file says it."""
    return world.record()


def committed(world: World, name: str, body: str, message: str = "a change") -> None:
    """A commit of the builder in the task's worktree."""
    path = world.worktree / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    run_git(world.worktree, "add", "--all")
    run_git(world.worktree, "commit", "--quiet", "--message", message)


def lock_path(world: World) -> Path:
    return world.checkout / ".lem" / "state" / "locks" / "serial.lock"


# Whether the serial lock is held: the probe a serial command runs, which prints its answer.
HELD = (
    "import fcntl, sys\n"
    "from pathlib import Path\n"
    "Path(sys.argv[2]).touch()\n"
    "stream = open(sys.argv[1], 'a+')\n"
    "try:\n"
    "    fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
    "    print('free')\n"
    "except BlockingIOError:\n"
    "    print('held')\n"
)


def test_the_checks_run_each_serial_command_after_the_commands_under_the_one_lock(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    probe = world.folder / "held.py"
    probe.write_text(HELD)
    ordinary = world.folder / "ordinary-ran"
    started = world.folder / "serial-ran"
    lock = lock_path(world)
    serial = f'["{sys.executable} -I {probe} {lock} {started}"]'
    settings(world, f'["test -f README.md && touch {ordinary}"]', serial)
    places.locks_folder(world.checkout / ".lem" / "state")
    grouped = checks_output.grouped
    wait_line = b"another serial test holds the lock (builder); this one waits"

    with lock.open("w+", encoding="utf-8") as builder:
        fcntl.flock(builder, fcntl.LOCK_EX)
        builder.write("builder\n")
        builder.flush()

        @contextmanager
        def observe(
            argv: list[str], cwd: Path, output: IO[bytes], grace: float
        ) -> Iterator[subprocess.Popen[bytes]]:
            with grouped(argv, cwd, output, grace) as proc:
                if argv[-3:-1] == ["serial", "--"]:
                    reached(
                        lambda: wait_line in os.pread(output.fileno(), 4096, 0),
                        "the serial wait",
                    )
                    assert proc.poll() is None
                    assert ordinary.exists()
                    assert not started.exists()
                    fcntl.flock(builder, fcntl.LOCK_UN)
                yield proc

        monkeypatch.setattr(checks_output, "grouped", observe)
        envelope = checks(capsys, world)

    assert envelope["ok"] is True, envelope
    assert started.exists()
    outcomes = record_of(world)["landing"]["checked"]["outcomes"]
    assert [(one.get("serial", False), one["passed"]) for one in outcomes] == [
        (False, True),
        (True, True),
    ]
    log = (world.task_folder / outcomes[1]["output"]).read_bytes()
    assert wait_line in log
    assert outcomes[1]["last"] == "held"
    size = record_of(world)["landing"]["checked"]["size"]
    assert (size["files"], size["lines"]) == (1, 2)
    assert due(capsys, world) == "read"


def test_a_serial_command_that_waits_for_the_lock_lends_the_landings_place_until_it_runs(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Task 2 of docs/plans/2026-12-08-test-runs-do-not-wait-behind-landings.md: the landing marks
    # its commands with LEM_LANDING, and its `lem serial`, whose parent holds the landing's
    # place, lends that place while it waits for the lock, then takes the lock and the place
    # back at one moment.
    home = folders.home_for_writing(os.environ)
    (home / "machine.toml").write_text("[load]\nstart = 0\nslots = 1\n")
    probe = world.folder / "held.py"
    probe.write_text(HELD)
    marked = world.folder / "marked"
    started = world.folder / "serial-ran"
    lock = lock_path(world)
    serial = f'["{sys.executable} -I {probe} {lock} {started}"]'
    settings(world, f'["printenv LEM_LANDING > {marked}"]', serial)
    places.locks_folder(world.checkout / ".lem" / "state")
    grouped = checks_output.grouped
    lent = home / "places" / "lent" / "1.lock"

    def lends() -> bool:
        if not lent.exists():
            return False
        with locks.tried(lent) as stream:
            return stream is None

    with lock.open("w+", encoding="utf-8") as builder:
        fcntl.flock(builder, fcntl.LOCK_EX)
        builder.write("builder\n")
        builder.flush()

        @contextmanager
        def observe(
            argv: list[str], cwd: Path, output: IO[bytes], grace: float
        ) -> Iterator[subprocess.Popen[bytes]]:
            with grouped(argv, cwd, output, grace) as proc:
                if argv[-3:-1] == ["serial", "--"]:
                    reached(lends, "the lend of the landing's place")
                    with locks.held(home / checks_gate.LOCK):
                        room = checks_place.room(home, 1, test=False)
                    assert room is not None
                    assert room.held == 0
                    assert proc.poll() is None
                    assert not started.exists()
                    fcntl.flock(builder, fcntl.LOCK_UN)
                yield proc

        monkeypatch.setattr(checks_output, "grouped", observe)
        envelope = checks(capsys, world)

    assert envelope["ok"] is True, envelope
    assert marked.read_text().split()[0] == SLUG
    assert checks_lender.MARK not in os.environ
    assert not lends()
    outcomes = record_of(world)["landing"]["checked"]["outcomes"]
    assert outcomes[1]["last"] == "held"
    logged = (home / checks_place.LOG).read_text().splitlines()
    told = [(one["act"], one.get("lend")) for one in map(json.loads, logged)]
    assert told == [
        ("take", None),
        ("free", "lend"),
        ("take", "return"),
        ("free", None),
    ]
    waits = [
        one.get("serial")
        for one in record_of(world)["journal"]
        if one["kind"] == "check-wait"
    ]
    assert waits == ["wait", "end"]


def test_a_red_command_leaves_the_serial_commands_out(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    marker = world.folder / "serial-ran"
    settings(world, '["test -f README.md", "false"]', f'["touch {marker}"]')
    refused = checks(capsys, world)
    assert refused["refusal"]["code"] == "red"
    assert "the checks are red on 1 command(s): false" in refused["refusal"]["why"]
    assert not marker.exists()
    found = record_of(world)
    assert found["landing"]["checked"]["outcome"] == "red"
    end = found["journal"][-1]
    assert (end["kind"], end["outcome"]) == ("check-end", "red")
    assert (
        end["say"]
        == f"{SLUG}: the checks are red on false; a builder repairs it, nothing for you"
    )
    assert due(capsys, world) == "checks"


# Criterion 3 of the plan 2026-11-28-full-run-guard-ignores-other-tasks: a command that prints its
# totals on standard output, then its red line on standard error, and exits 1.
RED_AFTER_TOTALS = (
    "echo 'total: 120 collected, 120 passed, 0 failed'; "
    "echo 'FAIL the run left a lock behind' >&2; exit 1"
)
RED_LINE = "FAIL the run left a lock behind"


def test_a_red_line_after_the_totals_reaches_the_record_the_refusal_status_and_the_lines(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    settings(world, f'["{RED_AFTER_TOTALS}"]')
    refused = checks(capsys, world)["refusal"]
    found = record_of(world)
    [outcome] = found["landing"]["checked"]["outcomes"]
    assert outcome["last"] == RED_LINE
    output = world.task_folder / outcome["output"]
    assert output.read_text().splitlines() == [
        "total: 120 collected, 120 passed, 0 failed",
        RED_LINE,
    ]
    assert refused["code"] == "red"
    assert refused["why"] == (
        f'the checks are red on 1 command(s): {RED_AFTER_TOTALS}, whose last line is "'
        f'{RED_LINE}" (its output: {output})'
    )
    [command] = found["journal"][-1]["commands"]
    assert (command["last"], command["output"]) == (RED_LINE, outcome["output"])
    ended = checks(capsys, world, "--status")["result"]["ended"]
    assert ended["failed"] == [
        {
            "name": RED_AFTER_TOTALS,
            "passed": False,
            "last": RED_LINE,
            "output": outcome["output"],
        }
    ]
    record = tasks.read(world.checkout / ".lem" / "state", SLUG)
    assert pr_checks.commands(record.landing.checked if record.landing else None) == (
        f"- check, `{RED_AFTER_TOTALS}`: {RED_LINE}",
    )
    end = record.journal[-1]
    assert isinstance(end, CheckEnd)
    [told, _] = tell_checks.ended(end)
    assert (told.head, told.sub) == ("Check failed", RED_LINE)


def test_the_checks_remove_what_their_commands_leave(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    exclude = world.checkout / ".git" / "info" / "exclude"
    exclude.write_text("__pycache__/\n.venv/\n")
    stale = world.worktree / "pkg" / "__pycache__"
    stale.mkdir(parents=True)
    (stale / "x.pyc").write_bytes(b"\0")
    (world.worktree / ".venv" / "__pycache__").mkdir(parents=True)
    settings(world, '["mkdir -p out/deep && touch out/deep/left.txt left.txt"]')
    assert checks(capsys, world)["ok"] is True
    removed = record_of(world)["landing"]["checked"]["removed"]
    assert removed["bytecode"] == ["pkg/__pycache__/"]
    assert removed["untracked"] == ["left.txt", "out/deep/left.txt"]
    assert (world.worktree / ".venv" / "__pycache__").is_dir()
    assert run_git(world.worktree, "status", "--porcelain") == ""


@pytest.mark.parametrize(
    ("command", "said"),
    [
        ("echo more >> README.md", "changed what git tracks"),
        (
            "git -c user.name=t -c user.email=t@t commit -q --allow-empty -m x",
            "made a commit",
        ),
    ],
    ids=["a tracked file", "a commit"],
)
def test_a_command_that_changes_the_tree_it_judges_is_refused(
    world: World, capsys: pytest.CaptureFixture[str], command: str, said: str
) -> None:
    settings(world, f'["{command}"]')
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "tracked-change"
    assert said in refused["why"]
    assert record_of(world)["landing"]["checked"]["outcome"] == "refused"


def test_a_fast_track_change_that_lowers_the_bar_passes_the_checks_on_its_track(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    committed(world, "calc.py", "import os  # " + "noqa\n")
    assert due(capsys, world) == "checks"
    assert checks(capsys, world)["ok"] is True
    found = record_of(world)
    assert (found["task"]["status"], found["task"]["shape"]["track"]) == (
        "landing",
        "small",
    )
    # no code reads the bar: the review finds the lowered bar in the diff and judges it
    assert "lowered" not in found["landing"]["checked"]
    assert due(capsys, world) == "read"


# A run that waits at the gate, and one whose command runs, each stopped by `--stop` from
# another process, as a session or the board does.

RUNNER = """
import sys
from pathlib import Path
sys.path[:0] = [sys.argv[1]]
from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.repo import RealRepo, git_env
from fakes.terminal import FakeTerminal
from lem.adapters import git_cli
from lem.app import wiring
from lem.cli import lazy
from lem.ports.place import Place
folder, checkout = Path(sys.argv[2]), Path(sys.argv[3])
repo = RealRepo(origin=folder / "origin.git", checkout=checkout, teammate=folder / "teammate", branch="main")
place = Place(checkout=checkout, home=folder / "home", environ=git_env())
ports = wiring.Ports(git=git_cli.bind(place), forge=LocalForge(remote=repo), terminal=FakeTerminal(), harness=FakeHarness(), tracker=FakeTracker(), judge=FakeJudge())
wiring.bound = lambda place: ports
sys.exit(lazy.main(["--repo", str(checkout), "land", "checks", sys.argv[4]]))
"""


def started_at(pid: int) -> str | None:
    """When the process `pid` started, as the process table says it; None when it is gone."""
    ran = subprocess.run(
        ["ps", "-o", "lstart=", "-p", str(pid)],
        capture_output=True,
        text=True,
        check=False,
    )
    return ran.stdout.strip() or None


@dataclass
class Children:
    """The children a case starts and the commands they start, each known by its pid and its
    start, and each ended when the case ends, also when an assertion failed after its start: a
    child gets the stop it would get from `--stop`, then a kill; a command's group a kill."""

    procs: list[subprocess.Popen[str]] = field(default_factory=list)
    groups: dict[int, str] = field(default_factory=dict)

    def own(self, pid_file: Path) -> int:
        """The command whose pid `pid_file` names, owned from now on."""
        pid = int(pid_file.read_text())
        started = started_at(pid)
        if started is not None:
            self.groups[pid] = started
        return pid

    def end_all(self) -> None:
        for proc in self.procs:
            if proc.poll() is None:
                proc.send_signal(signal.SIGTERM)
                try:
                    proc.wait(timeout=REACH)
                except subprocess.TimeoutExpired:
                    proc.kill()
            proc.communicate(timeout=REACH)
        for pid, started in self.groups.items():
            if started_at(pid) == started:
                os.killpg(pid, signal.SIGKILL)

    def left(self) -> list[int]:
        return [
            pid for pid, started in self.groups.items() if started_at(pid) == started
        ]


@pytest.fixture
def child(world: World) -> Iterator[Children]:
    """The children a case starts, each ended when the case ends."""
    held = Children()
    yield held
    held.end_all()
    assert held.left() == []


def running(world: World, started: Children) -> subprocess.Popen[str]:
    """`lem land checks SLUG` in a child of its own, with the skeleton's ports."""
    argv = [
        sys.executable,
        "-I",
        "-B",
        "-c",
        RUNNER,
        str(TESTS),
        str(world.repo.checkout.parent),
        str(world.checkout),
        SLUG,
    ]
    proc = subprocess.Popen(
        argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    started.procs.append(proc)
    return proc


def reached(look: object, what: str) -> None:
    """Wait until `look()` is true."""
    deadline = time.monotonic() + REACH
    while time.monotonic() < deadline:
        if callable(look) and look():
            return
        time.sleep(0.2)
    raise AssertionError(f"the child did not reach {what} in {REACH:g} s")


def test_status_names_a_run_that_waits_and_a_stop_there_ends_it_before_its_first_command(
    world: World, capsys: pytest.CaptureFixture[str], child: Children
) -> None:
    # The one landings' place is held by a run of no process of this case, so the checks wait
    # for a place (docs/plans/2026-12-12-fewer-test-runs-at-once.md, task 1).
    places_folder = machine(1) / checks_place.FOLDER
    places_folder.mkdir(exist_ok=True)
    with locks.held(places_folder / f"1{checks_place.LOCK}"):
        proc = running(world, child)

        def waits() -> bool:
            found = checks(capsys, world, "--status")["result"]
            return bool(found["running"] and found.get("waits"))

        reached(waits, "the gate")
        status = checks(capsys, world, "--status")["result"]
        wait = status["waits"]["wait"]
        assert (wait["held"], wait["places"]) == (1, 1), status
        assert status["waits"]["say"] == (
            f"{SLUG}: the checks wait for a place: 1 of 1 are held; they start {checks_said.FREE}"
        )
        stopped = checks(capsys, world, "--stop")["result"]
        out, _ = proc.communicate(timeout=REACH)
    assert (stopped["stopped"], stopped["pid"]) == (True, proc.pid)
    assert proc.returncode == 1
    assert "stopped before their first command" in out
    assert stopped["ended"]["result"] == "stopped"
    head = run_git(world.worktree, "rev-parse", "HEAD")
    assert record_of(world)["journal"][-1]["tip"] == head
    after = checks(capsys, world, "--status")["result"]
    assert after["running"] is False
    assert after["ended"]["resumed"].endswith(
        "stopped; the landing waits for your word"
    )
    assert not list((folders.home_for_writing(os.environ) / "load.line").glob("*.json"))


def test_a_stop_ends_the_command_that_runs_with_what_it_started_and_keeps_the_run_stopped(
    world: World, capsys: pytest.CaptureFixture[str], child: Children
) -> None:
    pid_file = world.folder / "command.pid"
    line = f"echo the test hangs here; echo $$ > {pid_file}; sleep 60"
    settings(world, f"[\"sh -c '{line}'\"]")
    proc = running(world, child)
    reached(lambda: pid_file.is_file() and pid_file.read_text().strip(), "its command")
    child.own(pid_file)
    status = checks(capsys, world, "--status")["result"]
    assert status["running"] is True
    assert status["seconds"] is not None
    assert "waits" not in status
    assert checks(capsys, world, "--stop")["result"]["stopped"] is True
    out, _ = proc.communicate(timeout=REACH)
    assert proc.returncode == 1
    assert "the checks were stopped" in out
    with pytest.raises(ProcessLookupError):
        os.kill(int(pid_file.read_text()), 0)
    found = record_of(world)
    assert found["landing"]["checked"]["outcome"] == "stopped"
    [stopped] = found["landing"]["checked"]["outcomes"]
    assert stopped["passed"] is False
    assert (
        world.task_folder / stopped["output"]
    ).read_text() == "the test hangs here\n"
    assert found["journal"][-1]["outcome"] == "stopped"
    assert due(capsys, world) == "checks"
    assert checks(capsys, world, "--stop")["result"]["stopped"] is False


# `lem serial` alone.


def serial(world: World, *words: str, wait: bool = True) -> subprocess.Popen[str]:
    """`lem serial -- WORDS` as a process of its own, as a project's suite starts it."""
    argv = [
        sys.executable,
        "-I",
        "-B",
        "-m",
        "lem",
        "--repo",
        str(world.checkout),
        "serial",
        "--",
        *words,
    ]
    proc = subprocess.Popen(
        argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    if wait:
        proc.communicate(timeout=REACH)
    return proc


def test_serial_passes_the_exit_status_through_runs_one_line_in_the_shell_and_refuses_none(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    assert serial(world, "exit 3").returncode == 3
    assert serial(world, "sh", "-c", "exit 4").returncode == 4
    said = serial(world, "echo one; echo two", wait=False)
    out, _ = said.communicate(timeout=REACH)
    assert out == "one\ntwo\n"
    assert (
        lem(capsys, world.checkout, "serial", "--", " ")["refusal"]["code"]
        == "serial-call"
    )
    assert lazy.main(["--repo", str(world.checkout), "serial"]) == 2
    assert "Missing argument" in capsys.readouterr().err


def test_two_runs_at_one_moment_take_turns_and_the_second_says_who_holds_the_lock(
    world: World, child: Children
) -> None:
    # Two places of the test runs, so that the second run reaches the serial lock.
    machine(2)
    ready = world.folder / "serial-ready"
    release = world.folder / "serial-release"
    finished = world.folder / "serial-finished"
    first = serial(
        world,
        sys.executable,
        "-I",
        "-c",
        "import sys, time; from pathlib import Path\n"
        "Path(sys.argv[1]).touch()\n"
        "while not Path(sys.argv[2]).exists(): time.sleep(0.05)\n"
        "Path(sys.argv[3]).touch()",
        str(ready),
        str(release),
        str(finished),
        wait=False,
    )
    child.procs.append(first)
    try:
        reached(ready.exists, "the serial lock")
        second = serial(world, "test", "-f", str(finished), wait=False)
        child.procs.append(second)
        assert second.stderr is not None
        readable, _, _ = select.select([second.stderr], [], [], REACH)
        assert readable, "the second run did not say it waits for the serial lock"
        assert f"another serial test holds the lock (pid {first.pid}" in (
            second.stderr.readline()
        )
        assert first.poll() is None
    finally:
        release.touch()
    second.communicate(timeout=REACH)
    assert second.returncode == 0
    assert first.wait(timeout=REACH) == 0


def test_a_stale_lock_file_of_a_dead_process_does_not_block(
    world: World, child: Children
) -> None:
    places.locks_folder(world.checkout / ".lem" / "state")
    lock_path(world).write_text("pid 99999, since 2026-11-19T10:18Z, in /x: sleep 60")
    started = time.monotonic()
    assert serial(world, "true").returncode == 0
    holder = subprocess.Popen(
        [sys.executable, "-c", HOLD_KILLED, str(lock_path(world))],
        stdout=subprocess.PIPE,
        text=True,
    )
    child.procs.append(holder)
    assert holder.stdout is not None
    assert holder.stdout.readline().strip() == "held"
    holder.send_signal(signal.SIGKILL)
    holder.wait(timeout=REACH)
    assert serial(world, "true").returncode == 0
    assert time.monotonic() - started < REACH


HOLD_KILLED = (
    "import fcntl, sys, time\n"
    "stream = open(sys.argv[1], 'a+')\n"
    "fcntl.flock(stream, fcntl.LOCK_EX)\n"
    "print('held', flush=True)\n"
    "time.sleep(120)\n"
)


def test_a_stopped_serial_run_ends_its_command_and_exits_as_the_signal_says(
    world: World, child: Children
) -> None:
    pid_file = world.folder / "stubborn.pid"
    line = f"trap '' TERM; echo $$ > {pid_file}; while :; do sleep 1; done"
    proc = serial(world, "sh", "-c", line, wait=False)
    child.procs.append(proc)
    reached(lambda: pid_file.is_file() and pid_file.read_text().strip(), "its command")
    child.own(pid_file)
    proc.send_signal(signal.SIGTERM)
    proc.communicate(timeout=REACH)
    assert proc.returncode == 128 + signal.SIGTERM
    with pytest.raises(ProcessLookupError):
        os.kill(int(pid_file.read_text()), 0)
    assert serial(world, "true").returncode == 0


# The polish pass of the standard track, on the same task made a task of that track.

PLAN = "docs/plans/receive.md"


def standard(world: World, tests: str = NO_TEST) -> None:
    """The task takes the standard track, with its recorded criteria in the plan the record
    names, and the owner's approval of them on that track, as a standard-track task's record
    holds them."""
    plan = CRITERIA.replace("Size: small", "Size: full") + tests
    committed(world, PLAN, plan + "\n## Tasks\n\n1. Say receive.\n", "docs: the plan")
    sheet = read.sheet_of(plan, PLAN)

    def full(found: Record) -> Record:
        shape = found.task.shape and replace(found.task.shape, track="full")
        small = found.task.criteria.approvals[-1]
        approval = replace(
            small,
            number=small.number + 1,
            by="owner",
            size="full",
            digest=digest.of_texts("full", small.criteria),
            replaces=small.number,
        )
        criteria = replace(
            found.task.criteria,
            size=sheet.size,
            why=sheet.why,
            digest=sheet.digest,
            criteria=sheet.criteria,
            approvals=(*found.task.criteria.approvals, approval),
        )
        task = replace(found.task, shape=shape, plan=Plan(path=PLAN), criteria=criteria)
        return replace(found, task=task)

    state = world.checkout / ".lem" / "state"
    tasks.update(state, SLUG, full, tasks.read(state, SLUG).revision)


def polish(capsys: pytest.CaptureFixture[str], world: World, *words: str) -> Envelope:
    return lem(capsys, world.checkout, "land", "polish", SLUG, *words)


def test_the_polish_pass_keeps_its_start_and_its_run_which_the_checks_take(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    assert polish(capsys, world)["refusal"]["code"] == "not-due"
    standard(world)
    assert polish(capsys, world, "--done")["refusal"]["code"] == "not-started"
    assert due(capsys, world) == "polish"
    brief = polish(capsys, world)["result"]
    tip = run_git(world.worktree, "rev-parse", "HEAD")
    assert (brief["done"], brief["before"], brief["frozen"]) == (False, tip, [PLAN])
    assert brief["commits"][-1].endswith("docs: the plan")
    assert polish(capsys, world)["result"]["before"] == tip
    assert due(capsys, world) == "polish"
    committed(world, "NOTES.md", "a note the pass corrected\n", "docs: a note")
    (world.worktree / "stray.txt").write_text("nobody committed me\n")
    dirty = polish(capsys, world, "--done")["refusal"]
    assert dirty["code"] == "not-due"
    assert "changes nobody committed" in dirty["why"]
    (world.worktree / "stray.txt").unlink()
    done = polish(capsys, world, "--done")
    assert done["ok"] is True, done
    kept = record_of(world)["landing"]["polished"]
    assert (kept["before"], kept["commits"]) == (tip, 1)
    assert "run" in kept
    assert due(capsys, world) == "checks"
    ran: list[object] = []
    monkeypatch.setattr(checks_criteria, "red", lambda *given: ran.append(given))
    assert checks(capsys, world)["ok"] is True
    assert ran == []
    assert polish(capsys, world, "--done")["refusal"]["code"] == "not-due"


def live_checks(world: World) -> list[str]:
    """The heads of the Timeline's live stretches of the checks, from the record as it is."""
    record = tasks.read(world.checkout / ".lem" / "state", SLUG)
    drawn = timeline_frame.frame_of(record, clock.now())
    return [
        one.head
        for one in timeline_drawn.drawn(record, drawn)
        if isinstance(one, Held) and one.live and one.lane == "checks"
    ]


@pytest.mark.parametrize("committed_pass", [False, True], ids=["no-commit", "commit"])
def test_the_check_end_says_if_the_criteria_tests_came_from_an_earlier_run(
    world: World,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    *,
    committed_pass: bool,
) -> None:
    committed(world, "tests/receive.sh", "grep -q receive README.md\n", "test: receive")
    standard(world, "   - test: `sh tests/receive.sh` in `tests/receive.sh`\n")
    assert polish(capsys, world)["ok"]
    if committed_pass:
        committed(world, "NOTES.md", "a note the pass corrected\n", "docs: a note")
    done = polish(capsys, world, "--done")
    assert done["ok"], done
    seen: list[list[str]] = []
    tested, judged, ran = (
        checks_criteria.red,
        checks_judge.criteria_of,
        checks_run.every,
    )

    def testing(workspace: places.Workspace, record: Record, now: Moment) -> Red:
        seen.append(live_checks(world))
        return tested(workspace, record, now)

    def looked(found: Red | None, taken: str | None) -> tuple[CriterionCheck, ...]:
        seen.append(live_checks(world))
        return judged(found, taken)

    def running(context: frame.Context) -> tuple[Outcome, ...]:
        seen.append(live_checks(world))
        return ran(context)

    monkeypatch.setattr(checks_criteria, "red", testing)
    monkeypatch.setattr(checks_judge, "criteria_of", looked)
    monkeypatch.setattr(checks_run, "every", running)
    checked = checks(capsys, world)
    assert checked["ok"], checked
    # the Timeline says that the tests of the criteria run while they run, before the first
    # command, and no more once their result is on record or the run took the one on record;
    # the judgment after the commands takes the preflight's check as it was
    if committed_pass:
        assert seen == [["The checks"], ["The checks"], ["The checks"]]
    else:
        assert seen == [
            ["The tests of the criteria run"],
            ["The checks"],
            ["The checks"],
            ["The checks"],
        ]
    assert live_checks(world) == []
    record = tasks.read(world.checkout / ".lem" / "state", SLUG)
    end = record.journal[-1]
    assert isinstance(end, CheckEnd)
    assert end.seconds is not None and end.seconds >= 0
    assert record.landing and record.landing.checked
    [criterion] = record.landing.checked.criteria
    assert criterion.red_on_base and criterion.green_on_tip
    if committed_pass:
        assert end.taken == criterion.taken_at == end.tip
        assert "taken from the earlier run" in tell_checks.took(end)
    else:
        assert end.taken is None and criterion.taken_at is None
        assert "taken from the earlier run" not in tell_checks.took(end)


def test_a_pass_that_changed_the_plan_or_rewrote_the_branch_is_refused(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    standard(world)
    start = polish(capsys, world)["result"]["before"]
    committed(world, PLAN, "# receive\n\nanother plan\n", "docs: the plan, changed")
    refused = polish(capsys, world, "--done")["refusal"]
    assert refused["code"] == "frozen"
    assert PLAN in refused["why"]
    run_git(world.worktree, "reset", "--quiet", "--hard", f"{start}~1")
    assert polish(capsys, world, "--done")["refusal"]["code"] == "rewritten"


def test_a_pass_that_started_before_the_base_moved_is_recorded_after_base(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    standard(world)
    start = polish(capsys, world)["result"]["before"]
    committed(world, "NOTES.md", "a note the pass corrected\n", "docs: a note")
    world.repo.outside_commit("main", {"OTHER.md": b"another task's file\n"})
    refused = polish(capsys, world, "--done")["refusal"]
    assert refused["code"] == "not-due", refused
    assert due(capsys, world) == "base"
    based = lem(capsys, world.checkout, "land", "base", SLUG)
    assert based["ok"] is True, based
    rebased = run_git(world.worktree, "rev-parse", "HEAD~1")
    assert rebased != start
    done = polish(capsys, world, "--done")
    assert done["ok"] is True, done
    kept = record_of(world)["landing"]["polished"]
    assert (kept["before"], kept["commits"]) == (rebased, 1)
    assert due(capsys, world) == "checks"


def test_a_hand_rebase_that_removes_the_start_is_still_refused_as_rewritten(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    standard(world)
    start = polish(capsys, world)["result"]["before"]
    committed(world, "NOTES.md", "a note the pass corrected\n", "docs: a note")
    world.repo.outside_commit("main", {"OTHER.md": b"another task's file\n"})
    run_git(world.worktree, "fetch", "--quiet", "origin")
    drop = f"sed -i.bak /^pick.{start[:7]}/d"
    run_git(
        world.worktree, "-c", f"sequence.editor={drop}", "rebase", "-i", "origin/main"
    )
    assert (
        run_git(world.worktree, "log", "--format=%H", "origin/main..HEAD").count(start)
        == 0
    )
    based = lem(capsys, world.checkout, "land", "base", SLUG)
    assert based["ok"] is True, based
    assert record_of(world)["landing"]["polished"]["before"] == start
    refused = polish(capsys, world, "--done")["refusal"]
    assert refused["code"] == "rewritten", refused
    assert refused["why"].startswith(
        f"the branch no longer holds {start[:9]}, the tip the polish pass started at"
    )
    assert (
        "something else than `lem land base` rewrote the task's commits"
        in refused["why"]
    )
    assert "git reflog" in refused["fix"]
    assert f"lem land next {SLUG}" in refused["fix"]


def test_checks_on_a_tip_that_lost_the_pass_give_the_pass_back(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    standard(world)
    polish(capsys, world)
    committed(world, "NOTES.md", "a note\n", "docs: a note")
    assert polish(capsys, world, "--done")["ok"] is True
    run_git(world.worktree, "reset", "--quiet", "--hard", "HEAD~1")
    committed(world, "OTHER.md", "another\n", "docs: another")
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "no-polish"
    assert "polished" not in record_of(world)["landing"]
    assert due(capsys, world) == "polish"


def test_a_pass_after_which_the_criteria_do_not_hold_is_refused(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    standard(world, "   - test: `sh tests/check.sh` in `tests/check.sh`\n")
    polish(capsys, world)
    committed(world, "README.md", "The README says recieve.\n", "docs: undo")
    refused = polish(capsys, world, "--done")["refusal"]
    assert refused["code"] == "criteria"
    assert refused["why"].startswith("after the polish pass the tests of the criteria")
    assert "polished" in record_of(world)["landing"]
    assert "after" not in record_of(world)["landing"]["polished"]


# The review of 2026-11-25 (`/tmp/lem-rebuild/reviews/land-checks/findings.md`): each case
# failed on the code before its change.


def criteria_tests(
    world: World, *tests: CriterionTest, no_test: str | None = None
) -> None:
    """The task's one criterion held by `tests`, or by none and `no_test`, in `criteria.md`,
    which the checks take into the record before their first command."""
    lines = [
        f"   - test: `{test.command}` in {', '.join(f'`{name}`' for name in test.files)}\n"
        for test in tests
    ]
    if no_test is not None:
        lines.append(f"   - no test: {no_test}\n")
    (world.task_folder / "criteria.md").write_text(CRITERIA + "".join(lines))


def recorded_tests(world: World, *tests: CriterionTest) -> None:
    """The task's one criterion held by `tests` in its record, as another command writes it
    while the checks run."""

    def tested(found: Record) -> Record:
        criteria = found.task.criteria
        criterion = replace(criteria.criteria[0], tests=tests)
        changed = replace(criteria, criteria=(criterion,))
        return replace(found, task=replace(found.task, criteria=changed))

    state = world.checkout / ".lem" / "state"
    tasks.update(state, SLUG, tested, tasks.read(state, SLUG).revision)


def test_a_criterion_that_changed_while_the_checks_waited_takes_no_proof_of_the_old_one(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    test = CriterionTest(command="sh tests/check.sh", files=("tests/check.sh",))
    criteria_tests(world, test)
    changed = replace(test, command="sh tests/check.sh --other")

    def owner_changes_it(gate: object) -> bool:
        recorded_tests(world, changed)
        return False

    monkeypatch.setattr(checks_gate.Gate, "passed", owner_changes_it)
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "contract-moved"
    found = record_of(world)
    assert "red" not in found["task"]["criteria"]
    assert found["landing"]["checked"]["outcome"] == "refused"
    assert due(capsys, world) == "checks"


def test_a_run_of_the_criteria_on_the_same_inputs_is_taken_with_no_fresh_worktree(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    test = CriterionTest(command="sh tests/check.sh", files=("tests/check.sh",))
    criteria_tests(world, test)
    made: list[str] = []
    real = checks_red_places.ready

    @contextmanager
    def counted(workspace: places.Workspace, slug: str) -> Iterator[tuple[Path, Path]]:
        made.append(slug)
        with real(workspace, slug) as both:
            yield both

    monkeypatch.setattr(checks_red_places, "ready", counted)
    assert checks(capsys, world)["ok"] is True
    assert made == [SLUG]
    # a fast-track task, with no polish pass: another command of the checks is no input of
    # the criteria's run, so the next run takes it and makes no worktree
    settings(world, '["test -f README.md", "true"]')
    assert checks(capsys, world)["ok"] is True
    assert made == [SLUG]
    tip = run_git(world.worktree, "rev-parse", "HEAD")
    record = tasks.read(world.checkout / ".lem" / "state", SLUG)
    end = record.journal[-1]
    assert isinstance(end, CheckEnd)
    assert end.taken == tip
    assert record.landing and record.landing.checked
    [criterion] = record.landing.checked.criteria
    assert (criterion.taken_at, criterion.red_on_base, criterion.green_on_tip) == (
        tip,
        True,
        True,
    )
    # `checks.serial` is an input: the next run makes its two worktrees again
    settings(world, '["test -f README.md", "true"]', '["true"]')
    assert checks(capsys, world)["ok"] is True
    assert made == [SLUG, SLUG]
    record = tasks.read(world.checkout / ".lem" / "state", SLUG)
    assert record.landing and record.landing.checked
    assert record.landing.checked.criteria[0].taken_at is None


def test_a_run_cut_off_after_its_first_command_leaves_no_old_pass_in_force(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    assert checks(capsys, world)["ok"] is True
    before = (world.checkout / ".lem" / "settings.toml").read_text()
    settings(world, '["test -f README.md", "true"]')
    ran = checks_run.every

    def cut(context: frame.Context) -> object:
        ran(context)
        raise Killed("after the first command")

    monkeypatch.setattr(checks_run, "every", cut)
    with pytest.raises(Killed):
        checks(capsys, world)
    capsys.readouterr()
    (world.checkout / ".lem" / "settings.toml").write_text(before)
    assert due(capsys, world) == "checks"


def test_the_serial_commands_stop_at_their_first_failure(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    marker = world.folder / "late"
    settings(world, '["true"]', f'["false", "touch {marker}"]')
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "red"
    assert not marker.exists()
    outcomes = record_of(world)["landing"]["checked"]["outcomes"]
    assert [one["command"] for one in outcomes] == ["true", "false"]


def test_a_criterion_with_no_test_and_no_reason_is_refused_before_the_first_command(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    marker = world.folder / "ran"
    settings(world, f'["touch {marker}"]')
    criteria_tests(world)
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "criteria"
    assert "names no test" in refused["why"]
    assert not marker.exists()


def test_a_test_line_that_names_a_file_the_branch_deleted_is_refused_before_the_gate(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    committed(world, "tests/old.sh", "grep -q receive README.md\n", "test: the word")
    run_git(world.worktree, "rm", "--quiet", "tests/old.sh")
    run_git(world.worktree, "commit", "--quiet", "--message", "test: it goes")
    named = ("tests/old.sh",)
    criteria_tests(world, CriterionTest(command="sh tests/old.sh", files=named))
    marker = world.folder / "ran"
    settings(world, f'["touch {marker}"]')

    def gate_reached(gate: object) -> bool:
        pytest.fail("the checks reached the load gate before they refused the line")

    monkeypatch.setattr(checks_gate.Gate, "passed", gate_reached)
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "criteria", refused
    assert refused["why"] == "criterion 1: 'tests/old.sh' is not a file on the branch"
    assert not marker.exists()


def test_a_stop_during_the_criteria_tests_keeps_the_run_stopped(
    world: World, capsys: pytest.CaptureFixture[str], child: Children
) -> None:
    pid_file = world.folder / "criterion.pid"
    script = f"echo $$ > {pid_file}; sleep 60\n"
    committed(world, "tests/check.sh", script, "test: a slow one")
    test = CriterionTest(command="sh tests/check.sh", files=("tests/check.sh",))
    criteria_tests(world, test)
    proc = running(world, child)
    reached(
        lambda: pid_file.is_file() and pid_file.read_text().strip(),
        "the criterion's test",
    )
    child.own(pid_file)
    assert checks(capsys, world, "--stop")["result"]["stopped"] is True
    out, _ = proc.communicate(timeout=REACH)
    assert proc.returncode == 1
    assert '"code":"stopped"' in out
    found = record_of(world)
    assert found["landing"]["checked"]["outcome"] == "stopped"
    assert found["journal"][-1]["outcome"] == "stopped"
    assert not list(world.worktree.parent.glob(f"{SLUG}.red-*"))


def test_serial_with_no_command_is_a_wrong_call_and_its_command_reads_its_input(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    assert lazy.main(["--repo", str(world.checkout), "serial"]) == 2
    assert "Missing argument" in capsys.readouterr().err
    argv = [sys.executable, "-I", "-B", "-m", "lem", "--repo", str(world.checkout)]
    said = subprocess.run(
        [*argv, "serial", "--", "read word; echo got $word"],
        input="hello\n",
        capture_output=True,
        text=True,
        timeout=REACH,
        check=False,
    )
    assert (said.returncode, said.stdout) == (0, "got hello\n")


def test_the_owners_drop_stops_the_running_checks_then_drops_the_task(
    world: World, capsys: pytest.CaptureFixture[str], child: Children
) -> None:
    pid_file = world.folder / "command.pid"
    settings(world, f"[\"sh -c 'echo $$ > {pid_file}; sleep 60'\"]")
    proc = running(world, child)
    reached(lambda: pid_file.is_file() and pid_file.read_text().strip(), "its command")
    child.own(pid_file)
    words = ("task", "move", SLUG, "dropped", "--line", "the owner drops it")
    dropped = lem(capsys, world.checkout, *words)
    assert dropped["ok"] is True, dropped
    out, _ = proc.communicate(timeout=REACH)
    assert proc.returncode == 1
    assert "the checks were stopped" in out
    with pytest.raises(ProcessLookupError):
        os.kill(int(pid_file.read_text()), 0)
    found = record_of(world)
    assert found["task"]["status"] == "dropped"
    assert found["landing"]["checked"]["outcome"] == "stopped"
    assert found["journal"][-1]["line"] == "the owner drops it"
    assert checks(capsys, world, "--status")["result"]["running"] is False


def test_a_file_untracked_before_the_checks_is_not_removed_and_start_refuses_it(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    (world.worktree / "mine.txt").write_text("the builder's own\n")
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "not-due"
    assert "changes nobody committed" in refused["why"]
    assert (world.worktree / "mine.txt").is_file()


def test_two_runs_of_the_checks_in_one_process_wait_on_no_clock_and_no_other_test(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    assert checks(capsys, world)["ok"] is True
    settings(world, '["test -f README.md", "true"]')
    started = time.monotonic()
    assert checks(capsys, world)["ok"] is True
    kinds = [entry["kind"] for entry in record_of(world)["journal"]]
    assert "check-wait" not in kinds
    assert time.monotonic() - started < REACH / 2


def test_a_green_run_whose_base_moved_with_a_conflict_during_it_says_the_rebase(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Criterion 6 of the plan 2026-11-30-moved-base-does-not-starve-a-task: the checks start
    # on main at X; a teammate's edit of the README's one line lands on main while they run;
    # the checks end green on X, and the line names the move onto main, not the review.
    judged = checks_verdict.judged
    moved: list[str] = []

    def moved_during(context: frame.Context, began: Moment) -> checks_verdict.Verdict:
        found = judged(context, began)
        moved.append(
            world.repo.outside_commit(
                "main", {"README.md": b"The README says hello.\n"}
            )
        )
        return found

    monkeypatch.setattr(checks_verdict, "judged", moved_during)
    envelope = checks(capsys, world)
    assert envelope["ok"] is True, envelope
    line = (
        f"{SLUG}: the checks passed; origin's base moved to {moved[0][:9]} with a "
        "conflict: the task goes onto it and the checks run again, nothing for you"
    )
    assert envelope["say"] == line
    end = record_of(world)["journal"][-1]
    assert (end["kind"], end["outcome"], end["say"]) == ("check-end", "passed", line)
    assert due(capsys, world) == "base"
