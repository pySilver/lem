"""`lem fence -- COMMAND`: a test run of a task's agent waits in the line of the load gate, then
runs and gives the command's own exit and output; a stop of its wait, or the end of a process
above it, takes it out of the line, and no other run waits for it (criteria 2, 3 and 4 of
`docs/plans/2026-11-30-load-fence-on-test-commands.md`).

The waits run in this process with the gate's gauges, so that no case depends on the machine's
own load; the command is a real process. The case of `<(...)` runs a real bash and a real `lem`.
"""

import os
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from typing import IO, TYPE_CHECKING

import psutil
import pytest

from lem.app.landing import (
    checks_gate,
    checks_group,
    checks_queue,
    checks_wanted,
    fence_run,
)
from lem.cli import lazy
from lem.kernel import folders
from lem.kernel.errors import Refusal
from lem.model.landing import checks_line

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

EXPORT = "export-notes"
GIFT = "gift-note"
THE_TEST = ".venv/bin/python -I -B tests --level unit tests/unit/landing/test_checks.py"
# A stand-in of the test of criterion 2: it counts its runs, says its one failed case and exits 1.
STAND_IN = (
    'echo run >> "$0"; echo "1 failed, 214 passed"; echo "a red case" >&2; exit 1'
)
# How long a case waits for a process to reach a point, in seconds (unmeasured estimate, with
# room for a loaded machine).
REACH = 30.0
# Where the story's clock starts, in seconds of the epoch: 2026-11-30 18:35 UTC.
SINCE = 1796063700.0


@dataclass
class Line:
    """The line in a home of its own, beside a throwaway repository with Lem set up; the other
    runs in it are entries with a process id of their own, held by open files of this process."""

    home: Path
    repo: Path
    lock: IO[str]
    pids: Iterator[int] = field(default_factory=lambda: iter(range(92001, 92100)))
    own: list[checks_queue.Own] = field(default_factory=list)

    @property
    def folder(self) -> Path:
        return self.home / checks_gate.LINE

    def join(self, slug: str, since: float, *, test: bool = False) -> checks_queue.Own:
        entry = checks_line.Entry(
            task=slug, repo=str(self.repo), since=since, test=test
        )
        made = checks_queue.joined(self.folder, entry, next(self.pids))
        self.own.append(made)
        return made

    def look(
        self, own: checks_queue.Own, now: float, load: float = 31.0
    ) -> checks_line.Look:
        return checks_wanted.seen(self.lock, self.folder, own, (load, 40.0), now).look

    def tasks(self) -> list[str]:
        entries = (
            checks_queue.entry_of(path.read_text())
            for path in self.folder.glob("*.json")
        )
        return sorted(entry.task for entry in entries if entry is not None)


@pytest.fixture
def line(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Line]:
    home = tmp_path / "home"
    home.mkdir()
    repo = tmp_path / "shop"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / ".lem").mkdir()
    monkeypatch.setattr(checks_gate.folders, "home_for_writing", lambda environ: home)
    monkeypatch.chdir(repo)
    with (home / checks_gate.LOCK).open("a+", encoding="utf-8") as lock:
        made = Line(home=home, repo=repo, lock=lock)
        yield made
        for own in made.own:
            checks_queue.leave(own)


@dataclass
class Steps:
    """The load each look reads, the clock, and what each pause does before the next look."""

    loads: list[float]
    clock: float = SINCE
    pauses: list[Callable[[], None]] = field(default_factory=list)
    slept: list[float] = field(default_factory=list)

    def gauges(self) -> checks_gate.Gauges:
        return checks_gate.Gauges(
            load=lambda: self.loads.pop(0), clock=lambda: self.clock, sleep=self.sleep
        )

    def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)
        self.clock += seconds
        if self.pauses:
            self.pauses.pop(0)()


def fenced(
    line: Line,
    steps: Steps,
    *words: str,
    above: tuple[psutil.Process, ...] | None = None,
) -> int:
    """`lem fence -- WORDS` of the task export-notes, with the steps' gauges."""
    return fence_run.ran(
        line.repo,
        ("--", *words),
        {"LEM_TASK": EXPORT},
        gauges=steps.gauges(),
        above=above,
    )


# Criterion 2: a test run in the background waits until the load is below the number, then runs,
# and gives the agent the test's own exit code and output.


def test_a_test_that_waits_at_118_runs_once_at_31_and_gives_its_exit_and_output(
    line: Line, capfd: pytest.CaptureFixture[str]
) -> None:
    runs = line.repo / "runs"
    steps = Steps(loads=[118.0, 118.0, 31.0])
    assert fenced(line, steps, "sh", "-c", STAND_IN, str(runs)) == 1
    assert runs.read_text() == "run\n"
    out, err = capfd.readouterr()
    assert out == "1 failed, 214 passed\n"
    assert err.splitlines() == [
        "lem fence: the load is 118, above 40; no run waits before this one",
        "a red case",
    ]
    assert steps.slept == [checks_gate.LOOK, checks_gate.LOOK]
    assert line.tasks() == []
    line.lock.seek(0)
    assert '"task":"export-notes"' in line.lock.read()
    alone = subprocess.run(
        ["sh", "-c", STAND_IN, str(runs)], capture_output=True, text=True, check=False
    )
    assert (alone.returncode, alone.stdout, alone.stderr) == (1, out, "a red case\n")


def test_one_word_is_a_line_for_the_shell_and_a_signal_gives_its_exit(
    line: Line, capfd: pytest.CaptureFixture[str]
) -> None:
    assert fenced(line, Steps(loads=[31.0]), "echo one && echo two; exit 3") == 3
    assert capfd.readouterr() == ("one\ntwo\n", "")
    later = Steps(loads=[31.0], clock=SINCE + checks_line.SPACING)
    killed = fenced(line, later, "kill -TERM $$")
    assert killed == checks_group.SIGNALLED + signal.SIGTERM


def test_a_call_with_no_command_is_refused_before_the_wait(line: Line) -> None:
    with pytest.raises(Refusal) as refused:
        fenced(line, Steps(loads=[]), " ")
    assert refused.value.code == "fence-call"
    assert line.tasks() == []


def test_the_run_is_the_task_of_its_session_or_no_task() -> None:
    assert fence_run.slug_of({"LEM_TASK": EXPORT}) == EXPORT
    assert fence_run.slug_of({"LEM_TASK": "Not a task"}) == fence_run.NO_TASK
    assert fence_run.slug_of({}) == fence_run.NO_TASK


def test_a_command_gets_the_descriptors_its_shell_passed(tmp_path: Path) -> None:
    config = {"XDG_CONFIG_HOME": str(tmp_path / "config")}
    home = folders.home_for_writing(config)
    # Far above any load, so that the run starts at once whatever the machine does.
    (home / "machine.toml").write_text("[load]\nstart = 100000\n")
    repo = tmp_path / "shop"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / ".lem").mkdir()
    environ = {**os.environ, **config}
    line = f"{sys.executable} -I -B -m lem fence -- bash -n <(printf 'true\\n')"
    ran = subprocess.run(
        ["bash", "-c", line],
        cwd=repo,
        env=environ,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert (ran.returncode, ran.stderr) == (0, "")


def test_the_command_lem_fence_runs_its_command_and_exits_as_it_did(
    line: Line, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(checks_gate, "start_of", lambda home: None)
    assert (
        lazy.main(["--repo", str(line.repo), "fence", "--", "sh", "-c", "exit 4"]) == 4
    )
    assert lazy.main(["fence", "--", "echo fenced"]) == 0
    assert capfd.readouterr().out == "fenced\n"
    assert lazy.main(["fence"]) == 2


# Criterion 3: a waiting test never blocks its agent, the agent can stop the wait, and a stopped
# wait leaves the line and holds no other run back.


def test_a_stopped_wait_leaves_the_line_and_holds_no_other_run_back(
    line: Line, capfd: pytest.CaptureFixture[str]
) -> None:
    gift = line.join(GIFT, SINCE + 300)
    later = line.join("receipt", SINCE + 60, test=True)
    seen: list[list[str]] = []

    def stop() -> None:
        seen.append(line.tasks())
        os.kill(os.getpid(), signal.SIGTERM)

    steps = Steps(loads=[118.0, 118.0], clock=SINCE, pauses=[stop])
    runs = line.repo / "runs"
    stopped = fenced(line, steps, "sh", "-c", STAND_IN, str(runs))
    assert stopped == checks_group.SIGNALLED + signal.SIGTERM
    assert seen == [[EXPORT, GIFT, "receipt"]]
    assert not runs.exists()
    assert line.tasks() == [GIFT, "receipt"]
    assert "a red case" not in capfd.readouterr().err
    landing = line.look(gift, SINCE + 400)
    assert (landing.go, landing.reason, landing.after) == (True, None, None)
    checks_queue.leave(gift)
    line.own.remove(gift)
    behind = line.look(later, SINCE + 400 + checks_line.SPACING)
    assert (behind.go, behind.after) == (True, None)


def test_a_wait_whose_process_above_ended_leaves_the_line(
    line: Line, capfd: pytest.CaptureFixture[str]
) -> None:
    shell = subprocess.Popen(["sleep", "60"])
    above = psutil.Process(shell.pid)

    def end_the_shell() -> None:
        shell.kill()
        shell.wait()

    steps = Steps(loads=[118.0], pauses=[end_the_shell])
    runs = line.repo / "runs"
    gone = fenced(line, steps, "sh", "-c", STAND_IN, str(runs), above=(above,))
    assert gone == checks_group.SIGNALLED + signal.SIGHUP
    assert not runs.exists()
    assert line.tasks() == []
    err = capfd.readouterr().err.splitlines()
    assert err == [
        "lem fence: the load is 118, above 40; no run waits before this one",
        fence_run.GONE_LINE,
    ]
    assert fence_run.GONE_LINE.startswith("lem fence: ")
    assert "did not run" in fence_run.GONE_LINE


def test_a_process_above_ends_when_it_is_gone_or_a_zombie_and_runs_while_it_lives() -> (
    None
):
    child = subprocess.Popen(["sleep", "60"])
    process = psutil.Process(child.pid)
    try:
        assert not fence_run.ended(process)
        assert not fence_run.ended(psutil.Process(1))
        child.kill()
        deadline = time.monotonic() + REACH
        while process.status() != psutil.STATUS_ZOMBIE and time.monotonic() < deadline:
            time.sleep(0.05)
        assert fence_run.ended(process)
    finally:
        child.kill()
        child.wait()
    assert fence_run.ended(process)
