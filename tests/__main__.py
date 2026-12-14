"""The one entry of Lem's tests: `.venv/bin/python -I -B tests --level LEVEL [PATHS...]`.

pytest runs in a child process, with no `PYTEST_*` variable and no PYTHONPATH: the owner's
shell sets `PYTEST_ADDOPTS=-p agterm_hud -p peer_planning_pytest`, PYTHONPATH and
PYTEST_XDIST_AUTO_NUM_WORKERS, and a runner that obeys them stops at once. The child also starts
without a variable whose name says it holds a secret (`levels.secret_name`), so that a case that
fails and prints its environment puts no token of the caller's shell into a check's output. The
child writes a mark when pytest returns, so a case that calls `os._exit` fails the run instead
of passing it.
After the child ended, a trip of the fence that no case took (`lem.kernel.fence`, the file
`reached` in the run's root) fails the run, with its line on standard error. The levels and what
each runs are in levels.py.

`--level full` holds the machine's lock and runs one child for each level, one after the
other, each as that level runs alone, but the release level, which neither it nor a landing runs
(`levels.RELEASE`); it prints a line after each level and ends with one
`total:` line, read from the counts each child writes into its own root; a level that fails does
not stop it. `--level landing` runs the six fast levels the same way, without the machine's
lock, then the task's own case files of journeys and browser, those its diff changes or adds, in
one child for each of the two levels; it runs no whole slow level, which the full level runs each
night on `main` and before a release. It stops at the first level that fails or has no result.
Its last line says which levels ran, each with its counts and a slow one with its case files, each
failed case by its name, each level with no result and why, each level that did not run after the
stop, that journeys and browser run each night and before a release, and why no slow case file
ran when the diff did not read; its notes that fail nothing come after that, as the paragraph of
the landing's two notes below says. The full run's browser level and the landing's browser case
files take the `lem serial` lock in the main checkout (`lem.app.landing.checks_serial`), so that
two such runs never go at the same time on one machine. `--level browser` alone takes no lock, so
that `lem serial` running it does not wait for itself. `--level landing` under a landing's checks
(`LEM_LANDING`) lends the place while it waits and takes it back with the lock
(`lem.app.landing.checks_lend`). A full run keeps its place while it holds the full-run lock. A
SIGTERM or SIGINT ends the level that runs or the wait for a lock, starts no later level, and the
last line says where the run stopped.

`--level release` with no paths, which step 2 of "A release" in AGENTS.md runs after the
version changes, runs the release level's own checks, then the six fast levels the way a landing
runs them, without the machine's lock, up to the first level that fails or has no result: a red
release check runs no fast level. Its last line gives the total, the levels that ran with their
counts, each failed case by its name, each level with no result and why, and each level that did
not run after the stop (`levels.release_line`), with exit 1 when a level failed; it says nothing
of journeys and browser, which the full run of step 1 ran whole, and reads no diff. `--level
release PATHS` runs only those files of `tests/release/`, as any level with a folder runs its
files. Neither a full run nor a landing runs the release level.

The last line of a landing ends with two notes that fail nothing. First, each sentence over 25
words of a guide or `README.md` that the diff changes, and of a diff it cannot read every such
sentence (`levels.sentences_named`, found through sentences.py; a guide that does not read leaves
the note out). Last, the note of the soft word limit: each text for agents the diff changes that
is over its soft word limit, and the sum of the texts when it is over the total and the diff
changes a text for agents; then each guide page the diff changes that is over its soft line, and
`all guides` when their sum is over the guides' total and the diff changes a guide page; each
with its ceiling. Of a diff it cannot read, it names every text and page over its line and each
sum over its total (`levels.soft_named`, read through words.py; a table, a text, a page or the
site's nav that does not read leaves out its part of the note and fails nothing).

The entry times each level's child. A level's line ends with its time against its budget
(`levels.BUDGETS`), a run of one level prints that after its child's `total:` line, and the last
line of a full run, a landing or a release names each level over its budget; that fails
nothing.
"""

import argparse
import os
import signal
import subprocess
import sys
import tempfile
import time
from contextlib import ExitStack, contextmanager, suppress
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping, Sequence
    from types import FrameType

    import levels as levels_module
    import sentences as sentences_module
    import words as words_module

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
    """A stop that came while the entry waited for a lock: the full run's or the browser's."""


class Stop:
    """The entry's handler of SIGTERM and SIGINT. It records the first signal, passes a SIGTERM
    on to the running child (the child stays in the caller's process group, so a Ctrl-C and a
    stop of the whole group reach it already, and the child takes only its first SIGTERM), and
    raises only while `raising` is set: in the wait for a lock, the full run's or the browser
    level's, where a blocking `flock` would go on waiting."""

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
        # A removal from os.environ inside the child would leave its own environment block,
        # which psutil still reads on macOS: the child starts without a secret's variable.
        env = {
            variable: value
            for variable, value in os.environ.items()
            if not levels.secret_name(variable)
        }
        started = time.monotonic()
        with subprocess.Popen(command, env=env) as child:
            stop.child = child
            # A stop that came while Popen started found no child to pass it on to.
            if stop.signum and not stop.passed:
                stop.pass_on(child)
            code = child.wait()
        seconds = time.monotonic() - started
        stop.child = None
        ended = levels.ended_of(name, root, code)
        return replace(ended, untaken=untaken(root), seconds=seconds)


def run_level(level: str, args: list[str]) -> int:
    """Run one level that is not `full`, `landing` or `release` with no paths; its child prints
    its own `total:` line, and the entry prints the level's time against its budget after it,
    which fails nothing."""
    import levels

    with Stop().handling() as stop:
        ended = run_in_child(level, args, stop)
    if stop.signum:
        return stop.status()
    print(levels.time_line(ended), flush=True)
    if ended.why == levels.NO_MARK and not ended.code:
        print("the test process exited before pytest returned", file=sys.stderr)
        return 1
    return ended.code or int(ended.untaken)


def browser_lock() -> Path:
    """The lock file of `lem serial` in the main checkout, from a worktree of it too; in the
    checkout of the entry when git names none, which then has no other checkout to share it.
    The state folder is made as `lem serial` makes it, with its marker, so that Lem does not
    take a folder this run made for the state of Lem 0.3."""
    import levels
    from lem.app.landing import checks_serial
    from lem.store import places

    checkout = levels.main_checkout(ROOT) or ROOT
    return places.locks_folder(places.state_of(checkout)) / checks_serial.LOCK


@dataclass
class Run:
    """The levels of a full run, a landing or a release, one after the other: how each ended,
    and how long the run waited for the browser lock. A full run keeps the machine's full-run
    lock."""

    stop: Stop
    snapshots: list[str]
    ended: list[levels_module.Ended] = field(default_factory=list)
    waited: float = 0.0
    full: bool = field(default=False, kw_only=True)

    def level(self, name: str, chosen: list[str]) -> bool:
        """Run one level in a child and print its line; the browser level under its lock.
        False when a stop came, after the line that says where."""
        import levels

        if self.stop.came():
            print(f"stopped before {name}", flush=True)
            return False
        try:
            with self.held(name):
                one = self.child(name, chosen)
        except Stopped:
            print("stopped while it waited for the browser lock", flush=True)
            return False
        self.ended.append(one)
        print(levels.level_line(one), flush=True)
        if self.stop.came():
            print(f"stopped during {name}", flush=True)
            return False
        return True

    def in_turn(
        self, names: Sequence[str], selections: Mapping[str, list[str] | None]
    ) -> bool:
        """Run each of `names` with what `selections` gives it, up to the first level that
        fails or has no result; a level with no folder (None) has none. False when a stop came,
        after the line that says where."""
        import levels

        for name in names:
            chosen = selections[name]
            if chosen is None and not self.stop.came():
                self.ended.append(levels.Ended(name, 1, why="no folder"))
                print(f"level {name}: no folder, no result", flush=True)
                return True
            if not self.level(name, chosen or []):
                return False
            if self.ended[-1].failed:
                return True
        return True

    def child(self, name: str, chosen: list[str]) -> levels_module.Ended:
        """The level as it runs alone, with the workers it takes alone; its child prints no
        total and its ESLint gate does not skip, as in a full run."""
        import levels

        workers = levels.parallel(name, snapshots=bool(self.snapshots))
        args = ["--lem-level", "full", *workers, *self.snapshots, *chosen]
        return run_in_child(name, args, self.stop)

    @contextmanager
    def held(self, name: str) -> Generator[None]:
        """The browser lock around the browser level, nothing around another; under a
        landing, the wait lends the place unless this run holds the full-run lock. A stop ends
        either lock wait: a blocking wait would go on."""
        from lem.app.landing import checks_lender, checks_serial

        with ExitStack() as stack:
            if name == "browser":
                shown = " ".join(["tests", *sys.argv[1:], "(its browser level)"])
                started = time.monotonic()
                self.stop.raising = True
                try:
                    lender = (
                        None if self.full else checks_lender.of_entry(os.environ, ROOT)
                    )
                    held = checks_serial.holding(browser_lock(), shown, lender)
                    stack.enter_context(held)
                finally:
                    self.stop.raising = False
                self.waited = time.monotonic() - started
            yield


def run_levels(stop: Stop, snapshots: list[str]) -> int:
    """Run each level of a full run, one after the other, under the lock the caller holds."""
    import levels

    run = Run(stop, snapshots, full=True)
    for name, chosen in levels.full_levels(HERE):
        if chosen is None and not stop.came():
            print(f"level {name}: no folder, not run", flush=True)
            continue
        if not run.level(name, chosen or []):
            return stop.status()
    print(levels.total_line(run.ended), flush=True)
    return int(any(one.failed for one in run.ended))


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


def run_landing(snapshots: list[str]) -> int:
    """Run the fast levels, then the task's own case files of each slow level, up to the first
    level that fails, and end with the line that says what ran, what failed and what did not run.
    A fast level with no folder has no result and fails the run."""
    import levels

    diff = levels.diff_of(ROOT)
    choice = levels.chosen(diff, ROOT)
    over = soft_band(diff)
    selections = dict(levels.full_levels(HERE))
    for name, files in choice.files:
        selections[name] = [str(ROOT / path) for path in files]
    with Stop().handling() as stop:
        run = Run(stop, snapshots)
        if not run.in_turn(choice.names, selections):
            return stop.status()
    long = long_sentences(diff)
    print(levels.landing_line(run.ended, choice, run.waited, over, long), flush=True)
    return int(any(one.failed for one in run.ended))


def run_release(snapshots: list[str], own: list[str]) -> int:
    """Run the release level's own checks, `own`, then the six fast levels, each as a landing
    runs it and with no lock, up to the first level that fails or has no result, and end with
    the line that says what ran, what failed and what did not run (`levels.release_line`)."""
    import levels

    selections = dict(levels.full_levels(HERE))
    selections[levels.RELEASE] = own
    with Stop().handling() as stop:
        run = Run(stop, snapshots)
        if not run.in_turn(levels.RELEASE_RUN, selections):
            return stop.status()
    print(levels.release_line(run.ended), flush=True)
    return int(any(one.failed for one in run.ended))


def soft_band(diff: levels_module.Diff) -> tuple[words_module.Band, ...]:
    """What the landing's last line names over the soft word limit (`levels.soft_named`), from
    the counts and the table that words.py reads: the band of the texts for agents, then the band
    of the guides. A band is left out when words.py, the table, a text, a page or the site's nav
    does not read (a scratch entry has no words.py): the unit level's word-count test fails for
    that, and the note is no check, so it never fails the landing."""
    import levels

    try:
        import words
    except ImportError:
        return ()
    bands = []
    with suppress(OSError, ValueError, KeyError, TypeError):
        agents = words.soft(words.counts(ROOT), words.table(ROOT))
        bands.append(levels.soft_named(agents, diff))
    with suppress(OSError, ValueError, KeyError, TypeError):
        found = words.guide_counts(ROOT)
        guides = words.soft(found, words.guide_table(ROOT), words.ALL_GUIDES)
        bands.append(levels.soft_named(guides, diff, found))
    return tuple(bands)


def long_sentences(diff: levels_module.Diff) -> tuple[sentences_module.Long, ...]:
    """The sentences over 25 words that the landing's last line names
    (`levels.sentences_named`), found by sentences.py in the guides and `README.md`. The tuple
    is empty when there is no long sentence to name or when sentences.py, the site's nav or a
    guide does not read. A scratch entry may have none of them. The note fails no run."""
    import levels

    try:
        import sentences

        found = sentences.long_sentences(ROOT)
    except ImportError, OSError, ValueError, KeyError, TypeError:
        return ()
    return levels.sentences_named(found, diff)


def untaken(root: Path) -> bool:
    """Print each trip of the fence that no case took, on standard error: a process reached a
    path outside the run's root outside every case, or after the phase of the case it names
    ended. Whether there was one."""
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
    if called.level == "landing":
        return run_landing(snapshots)
    if called.level == levels.RELEASE and not called.paths:
        return run_release(snapshots, chosen)
    workers = levels.parallel(called.level, snapshots=bool(snapshots))
    return run_level(
        called.level, ["--lem-level", called.level, *workers, *snapshots, *chosen]
    )


if __name__ == "__main__":
    sys.exit(main())
