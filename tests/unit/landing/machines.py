"""The machine of the cases on the places of the test runs (`test_places.py`, whose docstring
says why it is so) and on their time limit (`test_test_run_limit.py`): a home of Lem, a
repository that uses Lem, and real `lem fence` and `lem serial` processes through a runner that
looks every fifth of a second and writes each look of a run into `TASK.looks` of the
repository."""

import contextlib
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec
import psutil

from lem.app.landing import checks_place
from lem.kernel import folders

if TYPE_CHECKING:
    from collections.abc import Callable, Generator, Mapping
    from pathlib import Path

    import pytest

# How many looks of a run that waits a case watches, to see that it does not start.
STILL = 10
# The seconds a case gives an event of its runs before it fails: ten times the 60 s that ran out
# once on a loaded Mac (criterion-test-output-on-the-branch-kept, `r3-1-5febd59bce77.log`,
# 2026-12-08, a load of 40 or more). The load stayed above 40 from 23:47 to 00:09 UTC that night,
# so the bound has to hold under a load that lasts; that a run starts its test within 600 s of
# such a load is a guess, not a measurement.
REACH = 600.0
# The runner of the real `lem`: a look every fifth of a second, and each look of a run's gate one
# line of `TASK.looks` in its repository, `go` or `wait`, after the look and its pause.
LOOKED = (
    "import sys\n"
    "from lem.app.landing import checks_gate\n"
    "from lem.cli import lazy\n"
    "checks_gate.LOOK = 0.2\n"
    "looked = checks_gate.Gate.looked\n"
    "def written(gate, home):\n"
    "    found = looked(gate, home)\n"
    "    with (gate.repo / f'{gate.slug}.looks').open('a') as stream:\n"
    "        stream.write('go\\n' if found.go else 'wait\\n')\n"
    "    return found\n"
    "checks_gate.Gate.looked = written\n"
)
# The runner's last line, which runs the real `lem` with the patches before it.
EXIT = "sys.exit(lazy.main(sys.argv[1:]))\n"
RUNNER = LOOKED + EXIT
# A test that says it started, then runs until the case lets it end, or until its folder is gone:
# a loop whose parent died lost the cleanup of `made`, and once pytest removes the case's folder
# its stop file can never appear (pid 53163 ran a day under launchd, task no-leaked-test-loop,
# 2026-12-12).
TEST = (
    'touch "$0.started"; '
    'while [ ! -e "$0.stop" ] && [ -d "${0%/*}" ]; do sleep 0.05; done'
)


@dataclass
class Machine:
    """A home of Lem with its machine's settings, a repository that uses Lem, the runner of the
    real `lem` with a quick look, the run of each task, and the tasks whose run the case lets
    end."""

    home: Path
    repo: Path
    runner: Path
    environ: dict[str, str]
    runs: dict[str, subprocess.Popen[bytes]] = field(default_factory=dict)
    ending: set[str] = field(default_factory=set)

    def lem(self, *words: str) -> list[str]:
        """The words of a real `lem` through the runner."""
        return [sys.executable, "-I", "-B", str(self.runner), *words]

    def start(
        self,
        task: str,
        *words: str,
        key: str | None = None,
        extra: Mapping[str, str] | None = None,
    ) -> subprocess.Popen[bytes]:
        """A run of the task `task`, a process of its own, kept as `key` (the task when None),
        with the variables of `extra` added to its environment."""
        run = subprocess.Popen(
            words,
            cwd=self.repo,
            env={**self.environ, **(extra or {}), "LEM_TASK": task},
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        self.runs[key or task] = run
        return run

    def reached(self, found: Callable[[], object], what: str) -> None:
        """Wait until `found()` gives something true, looking every 0.05 s; fail at once, naming
        `what` and with its standard error, when a run ends that the case did not let end, and
        fail naming `what` when `REACH` seconds pass first."""
        deadline = time.monotonic() + REACH
        while not found():
            for task, run in self.runs.items():
                code = run.poll()
                if code is None or task in self.ending:
                    continue
                said = run.stderr.read().decode() if run.stderr else ""
                raise AssertionError(
                    f"the run of {task} ended with {code} before the case reached {what}: "
                    f"{said}"
                )
            if time.monotonic() >= deadline:
                raise AssertionError(f"the case did not reach {what} in {REACH:.0f} s")
            time.sleep(0.05)

    def looks(self, task: str) -> list[str]:
        """Each look of the gate of `task`'s run so far, `go` or `wait`."""
        path = self.repo / f"{task}.looks"
        return path.read_text().split() if path.exists() else []

    def still(self, task: str) -> None:
        """Wait while the run of `task` looks STILL more times, or until it goes; then it has not
        gone, nor started its test."""
        seen = len(self.looks(task))
        self.reached(
            lambda: len(self.looks(task)) >= seen + STILL or "go" in self.looks(task),
            f"{STILL} more looks of {task}",
        )
        assert "go" not in self.looks(task)
        assert not self.started(task)

    def ended(self, task: str) -> None:
        """The case lets the run of `task` end."""
        self.ending.add(task)

    def fence(self, task: str) -> subprocess.Popen[bytes]:
        """`lem fence -- TEST` of `task`, whose test marks `task.started` and runs until
        `task.stop`."""
        mark = str(self.repo / task)
        return self.start(task, *self.lem("fence", "--", "sh", "-c", TEST, mark))

    def started(self, task: str) -> bool:
        return (self.repo / f"{task}.started").exists()

    def stop(self, task: str) -> None:
        """Let the test of `task` end, and its run with it."""
        self.ended(task)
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


@contextlib.contextmanager
def made(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, runner_text: str = RUNNER
) -> Generator[Machine]:
    """A machine with two places of each kind and a start number far above any load, whose
    runner is `runner_text`; at the end, the test of each run the case started is let end, and
    the run is killed with what it started."""
    config = tmp_path / "config"
    environ = {**os.environ, "XDG_CONFIG_HOME": str(config)}
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config))
    home = folders.home_for_writing(environ)
    (home / "machine.toml").write_text("[load]\nstart = 100000\nslots = 2\n")
    repo = tmp_path / "shop"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / ".lem").mkdir()
    runner = tmp_path / "runner.py"
    runner.write_text(runner_text)
    machine = Machine(home=home, repo=repo, runner=runner, environ=environ)
    try:
        yield machine
    finally:
        # The stop file of every run's key first, so that a loop the kill below cannot reach
        # (its run gone before it) still ends.
        for name in machine.runs:
            machine.stop(name)
        for run in machine.runs.values():
            with contextlib.suppress(psutil.NoSuchProcess):
                for child in psutil.Process(run.pid).children(recursive=True):
                    child.kill()
            run.kill()
            run.wait()
            if run.stderr is not None:
                run.stderr.close()
