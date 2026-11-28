"""The one entry of Lem's tests: `.venv/bin/python -I -B tests --level LEVEL [PATHS...]`.

pytest runs in a child process, with no `PYTEST_*` variable and no PYTHONPATH: the owner's
shell sets `PYTEST_ADDOPTS=-p agterm_hud -p peer_planning_pytest`, PYTHONPATH and
PYTEST_XDIST_AUTO_NUM_WORKERS, and a runner that obeys them stops at once. The child writes a
mark when pytest returns, so a case that calls `os._exit` fails the run instead of passing it.
After the child ended, a trip of the fence that no case took (`lem.kernel.fence`, the file
`reached` in the run's root) fails the run, with its line on standard error. The levels and what
each runs are in levels.py.

`--level full` holds the machine's lock and runs one child for each level, one after the
other, each as that level runs alone; it prints a line after each level and ends with one
`total:` line, read from the counts each child writes into its own root. A SIGTERM or SIGINT
ends the level that runs, starts no later one, and the last line says where the run stopped.
"""

import argparse
import os
import signal
import subprocess
import sys
import tempfile
from contextlib import contextmanager, suppress
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator
    from types import FrameType

    import levels as levels_module

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VENV = ROOT / ".venv"


def interrupt(signum: int, frame: FrameType | None) -> None:
    """End the child's run on its first SIGTERM as a Ctrl-C does: xdist's controller ends its
    workers, and the counts and the completed mark are still written. A stop of the whole
    process group reaches the child twice, from the group and passed on by the entry, so a
    later SIGTERM is ignored: a second KeyboardInterrupt would cut pytest's own ending."""
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    signal.default_int_handler(signum, frame)


def run_pytest(root: Path, args: list[str]) -> int:
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(HERE))
    for name in tuple(os.environ):
        if name.startswith("PYTEST_") or name == "PYTHONPATH":
            del os.environ[name]
    os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    signal.signal(signal.SIGTERM, interrupt)

    import pytest

    from conftest import Setup
    from levels import COMPLETED

    code = pytest.main(
        [
            "-c",
            str(ROOT / "pyproject.toml"),
            "--lem-lines",
            *args,
        ],
        plugins=[Setup(root)],
    )
    (root / COMPLETED).touch()
    return code


class Stopped(Exception):
    """A stop that came while the entry waited for the full run's lock."""


class Stop:
    """The entry's handler of SIGTERM and SIGINT. It records the first signal, passes a SIGTERM
    on to the running child (the child stays in the caller's process group, so a Ctrl-C and a
    stop of the whole group reach it already, and the child takes only its first SIGTERM), and
    raises only while `raising` is set: in the wait for the lock, where a blocking `flock`
    would go on waiting."""

    def __init__(self) -> None:
        self.signum = 0
        self.child: subprocess.Popen[bytes] | None = None
        self.passed = False
        self.raising = False

    def __call__(self, signum: int, _frame: object) -> None:
        self.signum = self.signum or signum
        if signum == signal.SIGTERM and self.child is not None:
            self.pass_on(self.child)
        if self.raising:
            raise Stopped

    def pass_on(self, child: subprocess.Popen[bytes]) -> None:
        # Popen.wait may hold its lock when this handler runs.
        self.passed = True
        with suppress(ProcessLookupError):
            os.kill(child.pid, signal.SIGTERM)

    def came(self) -> bool:
        """Whether a stop came."""
        return bool(self.signum)

    def status(self) -> int:
        """The exit status of a run this stop ended: 143 for a SIGTERM, 130 for a SIGINT."""
        return 128 + self.signum

    @contextmanager
    def handling(self) -> Generator[Stop]:
        """This stop's handler in place of the caller's, for the run's whole length."""
        old_int = signal.signal(signal.SIGINT, self)
        old_term = signal.signal(signal.SIGTERM, self)
        try:
            yield self
        finally:
            signal.signal(signal.SIGTERM, old_term)
            signal.signal(signal.SIGINT, old_int)


def run_in_child(name: str, args: list[str], stop: Stop) -> levels_module.Ended:
    """Run pytest with `args` in a child, and read how it ended before its root goes."""
    import levels

    with tempfile.TemporaryDirectory(prefix="lem-test-") as directory:
        root = Path(directory)
        command = [
            sys.executable,
            "-I",
            "-B",
            "-c",
            (
                "import runpy, sys; from pathlib import Path; "
                "run = runpy.run_path(sys.argv[1])['run_pytest']; "
                "sys.exit(run(Path(sys.argv[2]), sys.argv[3:]))"
            ),
            str(HERE / "__main__.py"),
            str(root),
            *args,
        ]
        stop.passed = False
        with subprocess.Popen(command) as child:
            stop.child = child
            # A stop that came while Popen started found no child to pass it on to.
            if stop.signum and not stop.passed:
                stop.pass_on(child)
            code = child.wait()
        stop.child = None
        return replace(levels.ended_of(name, root, code), untaken=untaken(root))


def run_level(level: str, args: list[str]) -> int:
    """Run one level that is not `full`; its child prints its own `total:` line."""
    import levels

    with Stop().handling() as stop:
        ended = run_in_child(level, args, stop)
    if stop.signum:
        return stop.status()
    if ended.why == levels.NO_MARK and not ended.code:
        print("the test process exited before pytest returned", file=sys.stderr)
        return 1
    return ended.code or int(ended.untaken)


def run_levels(stop: Stop, snapshots: list[str]) -> int:
    """Run each level of a full run, one after the other, under the lock the caller holds."""
    import levels

    state = levels.real_state(HERE)
    before = levels.listing(state)
    ended: list[levels.Ended] = []
    for name, chosen in levels.full_levels(HERE):
        if stop.came():
            print(f"stopped before {name}", flush=True)
            return stop.status()
        if chosen is None:
            print(f"level {name}: no folder, not run", flush=True)
            continue
        workers = levels.parallel(name, snapshots=bool(snapshots))
        one = run_in_child(
            name, ["--lem-level", "full", *workers, *snapshots, *chosen], stop
        )
        ended.append(one)
        print(levels.level_line(one), flush=True)
        if stop.came():
            print(f"stopped during {name}", flush=True)
            return stop.status()
    harm = levels.changed(state, before)
    if harm is not None:
        print(harm, file=sys.stderr, flush=True)
    print(levels.total_line(ended, state_changed=harm is not None), flush=True)
    return int(harm is not None or any(one.failed for one in ended))


def run_full(snapshots: list[str]) -> int:
    """Hold the machine's lock of a full run from before its first level to after its last."""
    import levels

    with Stop().handling() as stop:
        try:
            stop.raising = True
            with levels.lock_of("full"):
                stop.raising = False
                return run_levels(stop, snapshots)
        except Stopped:
            print("stopped while it waited for the lock", flush=True)
            return stop.status()


def untaken(root: Path) -> bool:
    """Print each trip of the fence that no case took, on standard error: a process outside
    every case reached a path outside the run's root. Whether there was one."""
    from lem.kernel import fence

    trips = fence.left(root)
    for trip in trips:
        where = trip.case or "outside every case of pytest"
        print(f"FAIL {trip.said()}, and no case took it ({where})", file=sys.stderr)
    return bool(trips)


def main() -> int:
    sys.path.insert(0, str(HERE))
    import levels

    parser = argparse.ArgumentParser(
        prog=".venv/bin/python -I -B tests",
        description="Run one level of Lem's tests, or the files of a level named.",
    )
    parser.add_argument("--level", required=True, choices=levels.LEVELS)
    parser.add_argument(
        "--snapshots",
        choices=("create", "fix"),
        help="let inline-snapshot write the values snapshot() lacks (create) or "
        "gets wrong (fix) into the test files; then run ruff format",
    )
    parser.add_argument("paths", nargs="*", help="files or folders of the level")
    called = parser.parse_args()
    if Path(sys.prefix).resolve() != VENV.resolve():
        print(
            f"FAIL the tests run on {VENV / 'bin' / 'python'}, not on "
            f"{sys.executable}: run uv sync --locked at the root of the checkout, then "
            ".venv/bin/python -I -B tests --level LEVEL"
        )
        return 1
    try:
        chosen = levels.selection(HERE, called.level, called.paths)
    except levels.WrongCall as wrong:
        parser.error(str(wrong))
    snapshots = [f"--inline-snapshot={called.snapshots}"] if called.snapshots else []
    if called.level == "full":
        return run_full(snapshots)
    workers = levels.parallel(called.level, snapshots=bool(snapshots))
    state = levels.real_state(HERE)
    before = levels.listing(state)
    code = run_level(
        called.level, ["--lem-level", called.level, *workers, *snapshots, *chosen]
    )
    harm = levels.changed(state, before)
    if harm is not None:
        print(harm, file=sys.stderr)
        return code or 1
    return code


if __name__ == "__main__":
    sys.exit(main())
