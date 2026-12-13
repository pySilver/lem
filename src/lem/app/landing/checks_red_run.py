"""One run of the check of the criteria: each side's worktree, its `checks.setup`, and each test,
on the branch and on the base with the test files laid over it (`criteria.cmd_red` on `main`).

Each command, and each git that may run a hook of the repository (`worktree add`, `checkout`),
starts in a process group of its own, which is stopped when it ends and when the run is cut off,
with its output in a file or nowhere: a process a command left behind would hold a pipe open. A
test of a suite in `checks.serial` runs under the repository's serial lock, through `lem serial`.
What a test printed is kept in files of the task's folder (`checks_red_words.py`): its end on
each side, always, which the review reads to judge whether it ran on the branch and whether its
failure on the base shows that the change is absent; the run gives those ends with its outcomes,
and they are written once it ended (`checks_criteria.red`). On the branch, the whole of it is
kept at once when it fails there, and the refusal names that file, since with only its exit
nobody could read why it failed. What a command of `checks.setup` printed is kept there too when
it fails, and its refusal names that file.

The run of `lem criteria red` alone holds a place of the test runs for the run of its tests
(`placed`, with the `Gate` that command gives), and has the time limit of a test run that an
agent starts (`checks_group.LIMIT`, the owner's rule of 2026-12-10): one limit over the whole
run, from its place's take to its end, each command of `checks.setup`, each git and each test of
both sides among them (`ends`). At the limit the command that runs has its group stopped, no
further command starts, and the run is refused in words that say so, so that no test reads as
proved; its worktrees go as after a stop (`checks_red_places.kept`), and its place is freed. The
check of a landing runs inside the landing's place, and the check of the polish pass inside a
landing's place only when the criteria name a test (`polish_run.placed`); neither has a limit.

A git of the run that fails is refused with a mark of its own beside the code `criteria`
(`GitFailed`, the owner's O1a): only the owner puts the repository right, so the check holds the
task for his step (`checks_criteria.red`), while each other refusal of the code stays the
session's to repair.
"""

import os
import subprocess
import sys
import time
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters.git_cli_shell import GIT, own
from lem.app.landing import checks_group, checks_red_words, fence_run
from lem.kernel import errors, procs
from lem.model.landing import checks_red
from lem.records.red import Inputs, Red, RedTest, SetupRun, WithoutTest

if TYPE_CHECKING:
    from collections.abc import Generator

    from lem.app.landing import checks_gate
    from lem.records.base import Moment

# How long a command gets after its term and after its kill, in seconds, and how long the serial
# wrapper gets after its term: its own stop gives its command a term, 3 s, a kill and 3 s more,
# and one second is left for its exit. A wrapper killed before its stop ends would leave a test
# that ignores a term running, with the lock free.
GRACE = 3.0
SERIAL_GRACE = 7.0
SHELL = "/bin/sh"
BRANCH = "branch"
BASE = "base"
CODE = "criteria"
# The tests and the setup runs of a run.
type Tests = tuple[RedTest, ...]
type Setups = tuple[SetupRun, ...]
type Ends = tuple[checks_red_words.End, ...]


class GitFailed(errors.Refusal):
    """The refusal of a git of the run that failed, which only the owner puts right: its code
    is `criteria`, as for every refusal of the run, and the class is its mark."""


def remade(failure: errors.Refusal, why: str) -> errors.Refusal:
    """`failure` made again with `why`, its fix, the code of the run, and its mark when it is
    git's (`GitFailed`), so that a place that says more of it keeps the mark."""
    kind = GitFailed if isinstance(failure, GitFailed) else errors.Refusal
    return kind(CODE, why, failure.fix)


def past() -> errors.Refusal:
    """The refusal of a run past its time limit (`checks_group.LIMIT`)."""
    span = checks_group.span_of(checks_group.LIMIT)
    return errors.Refusal(
        CODE,
        f"the check ran past its time limit of {span}, so Lem stopped the command that ran "
        "and started no other",
        "find the test or the command of checks.setup that does not end, then run lem "
        "criteria red again",
    )


def left_of(ends: float | None) -> float | None:
    """The seconds left until the run's limit ends at `ends` (`time.monotonic`), None for no
    limit; refused when none is left, so that no further command starts."""
    if ends is None:
        return None
    left = ends - time.monotonic()
    if left <= 0:
        raise past()
    return left


@contextmanager
def placed(gate: checks_gate.Gate | None) -> Generator[float | None]:
    """The run's place of the test runs, when `gate` is given (`lem criteria red` alone): wait
    at the gate, hold the place to the run's end however it ends, and give the moment its limit
    ends (`time.monotonic`), `checks_group.LIMIT` after the take; None, no limit, with no gate,
    and under Lem's own checks or inside a run that holds a place (`fence_run.limit_of`)."""
    if gate is None:
        yield None
        return
    with ExitStack() as freeing:
        freeing.callback(gate.freed)
        gate.passed()
        limit = fence_run.limit_of(os.environ)
        yield None if limit is None else time.monotonic() + limit


def git_failed(args: tuple[str, ...], words: str) -> GitFailed:
    """The refusal of a git of the run that failed with `args`, in its `words`, with its mark
    (`GitFailed`)."""
    named = " ".join(args[:2])
    return GitFailed(
        CODE,
        f"git {named} failed: {words}",
        "the owner reads git's words, puts the repository right, and runs the check again",
    )


class Stop(msgspec.Struct, frozen=True, kw_only=True):
    """How a command of the run is stopped: the seconds its group has after the term, and the
    moment the run's limit ends (`time.monotonic`), None for no limit."""

    grace: float = GRACE
    ends: float | None = None


def exit_of(
    argv: list[str],
    where: Path,
    output: procs.Output,
    env: procs.Environment,
    stop: Stop,
) -> int:
    """Run one command in a group of its own, its output to `output` or nowhere, and give its
    exit; the group is stopped after it, when the run is cut off while it runs, and when the
    run's limit ends (`left_of`), which refuses the run (`past`)."""
    left = left_of(stop.ends)
    with ExitStack() as stack:
        sink = output or stack.enter_context(Path(os.devnull).open("wb"))
        proc = procs.start_group(argv, where, env, sink)
        stack.callback(procs.stop_group, proc, stop.grace, GRACE, whole_group=False)
        try:
            return proc.wait(timeout=left)
        except subprocess.TimeoutExpired:
            raise past() from None


def set_up(command: str, place: Path, kept: Path, ends: float | None) -> int:
    """Run one command of `checks.setup` in a fresh worktree, and give its exit; what it printed
    is kept whole in `kept` when it fails, and nowhere when it succeeds."""
    with checks_red_words.printed() as output:
        argv = [SHELL, "-c", command]
        code = exit_of(argv, place, output, os.environ, Stop(ends=ends))
        if code:
            checks_red_words.whole(kept, output)
    return code


def outcome(
    test: RedTest,
    passed: int,
    failed: int,
    output: Path,
    carried: tuple[str, ...],
) -> RedTest:
    """One test's outcome on both sides, and what went wrong with it; `output` keeps what it
    printed when it failed on the branch, and `carried` names the files laid over the base
    that the branch changed."""
    problem = checks_red.problem_of(passed, failed, carried, str(output))
    return msgspec.structs.replace(
        test, on_branch=passed, on_base=failed, problem=problem
    )


class Side(msgspec.Struct, frozen=True, kw_only=True):
    """One side's run of the tests, `branch` or `base` (`name`): for each its exit and the end
    of what it printed there, with the name of the file of the task's folder that will keep
    it."""

    name: str
    ran: tuple[tuple[int, checks_red_words.End], ...]

    @property
    def codes(self) -> tuple[int, ...]:
        """The tests' exits, in their order."""
        return tuple(code for code, _ in self.ran)

    @property
    def ends(self) -> Ends:
        """The end of what each test printed on this side, in their order."""
        return tuple(end for _, end in self.ran)

    def heard(self, tests: Tests) -> Tests:
        """Each test with the file that keeps the end of what it printed on this side."""
        return tuple(
            self.named(test, end.name)
            for test, (_, end) in zip(tests, self.ran, strict=True)
        )

    def named(self, test: RedTest, name: str) -> RedTest:
        """The test with `name` as the file of this side's key."""
        if self.name == BRANCH:
            return msgspec.structs.replace(test, branch_output=name)
        return msgspec.structs.replace(test, base_output=name)


class Heard(msgspec.Struct, frozen=True, kw_only=True):
    """What a run of both sides gives: each test's outcome, with the files that will keep the
    end of what it printed on each side, each setup command's exit, and those ends, in memory
    until the run ended."""

    tests: Tests
    setups: Setups
    ends: Ends

    def write(self, folder: Path) -> None:
        """Write each end into its file of the task's `folder`, in the place of an earlier
        run's: once the run ended and its worktrees were removed, just before its record
        (`checks_criteria.red`)."""
        for end in self.ends:
            end.write(folder)


class Run(msgspec.Struct, frozen=True, kw_only=True):
    """What one run needs: the main checkout, the task's folder, its five inputs, each test as
    its outcome will name it, the criteria without one, their digest, the files laid over the
    base, the files the branch changed, for each test the file that keeps what it printed
    when it fails on the branch (`checks_red_words.kept_files`), and the moment the run's limit
    ends (`time.monotonic`, `placed`), None for no limit."""

    checkout: Path
    folder: Path
    found: Inputs
    tests: Tests
    without: tuple[WithoutTest, ...]
    digest: str
    laid: tuple[str, ...]
    changed: tuple[str, ...]
    kept: tuple[Path, ...]
    ends: float | None = None

    def git(self, where: Path, *args: str) -> None:
        """A git that may run a hook, in a group of its own; what it says goes to a file, never
        a pipe, and a failure is refused in its words."""
        with checks_red_words.printed() as output:
            argv = [GIT, "-C", str(where), *args]
            stop = Stop(ends=self.ends)
            code = exit_of(argv, where, output, own(os.environ), stop)
            output.seek(0)
            words = output.read().decode(errors="replace").strip()
        if code:
            raise git_failed(args, words)

    def test(self, command: str, where: Path, output: procs.Output) -> int:
        """Run one test through a shell, as the checks run, its output to `output`; a test of a
        suite that needs the machine to itself runs under the serial lock, through `lem
        serial`."""
        if not checks_red.Command(command).needs_serial(self.found.serial):
            argv = [SHELL, "-c", command]
            return exit_of(argv, where, output, os.environ, Stop(ends=self.ends))
        repo = str(self.checkout)
        argv = [
            sys.executable,
            "-B",
            "-m",
            "lem",
            "--repo",
            repo,
            "serial",
            "--",
            command,
        ]
        stop = Stop(grace=SERIAL_GRACE, ends=self.ends)
        return exit_of(argv, where, output, os.environ, stop)

    def tried(
        self, side: str, place: Path, index: int
    ) -> tuple[int, checks_red_words.End]:
        """Run the test at `index` on one side, and give its exit and the end of what it
        printed, in memory, with the name of its file by the test's place among its
        criterion's tests (`checks_red_words.place_of`). What it printed on the branch is kept
        whole in its file at once when it fails there, since its refusal names that file."""
        test = self.tests[index]
        name = checks_red_words.tail(
            test, checks_red_words.place_of(self.tests, index), side
        )
        with checks_red_words.printed() as output:
            code = self.test(test.command, place, output)
            if side == BRANCH and code:
                checks_red_words.whole(self.kept[index], output)
            return code, checks_red_words.End.of(name, output)

    def setup(self, side: str, place: Path, setups: list[SetupRun]) -> None:
        """Run each command of `checks.setup` in a fresh worktree; one that fails is refused, as
        no test could run there, and the refusal names the file that keeps what it printed."""
        kept = checks_red_words.setup_file(self.folder, side)
        for command in self.found.setup:
            code = set_up(command, place, kept, self.ends)
            setups.append(SetupRun(on=side, command=command, exit=code))
            if code:
                fresh = (
                    "a fresh worktree of the branch"
                    if side == BRANCH
                    else "a fresh worktree of the base commit, with the test files laid over it"
                )
                raise errors.Refusal(
                    CODE,
                    f"`{command}` of checks.setup failed in {fresh} (exit {code}; what it "
                    f"printed is in {kept}), so no test could run there",
                    "correct that command in .lem/settings.toml",
                )

    def side(self, side: str, place: Path, setups: list[SetupRun]) -> Side:
        """Make one side's worktree, set it up, and run each test there: their exits, and
        the end of what each printed there."""
        rev = self.found.tip if side == BRANCH else self.found.base
        self.git(self.checkout, "worktree", "add", "-q", "--detach", str(place), rev)
        if side == BASE and self.laid:
            self.git(place, "checkout", self.found.tip, "--", *self.laid)
        self.setup(side, place, setups)
        count = len(self.tests)
        ran = [self.tried(side, place, at) for at in range(count)]
        return Side(name=side, ran=tuple(ran))

    def outcomes(self, places: tuple[Path, Path]) -> Heard:
        """Run both sides, the branch first: what they gave (`Heard`), whose ends the caller
        writes once the run ended. A test that passes on the base too is told the files of the
        overlay that the branch changed (`checks_red.overlaid`, which the review is told
        too)."""
        setups: list[SetupRun] = []
        green = self.side(BRANCH, places[0], setups)
        red = self.side(BASE, places[1], setups)
        carried = checks_red.overlaid(self.laid, self.changed)
        ran = zip(
            red.heard(green.heard(self.tests)),
            green.codes,
            red.codes,
            self.kept,
            strict=True,
        )
        return Heard(
            tests=tuple(outcome(*each, carried) for each in ran),
            setups=tuple(setups),
            ends=green.ends + red.ends,
        )

    def red(self, now: Moment, tests: Tests, setups: Setups) -> Red:
        """The run as its record keeps it: it holds when no test has a problem. What the base
        run lacked is every file the branch changed that no test line names, by the normal
        form of each name (`checks_red.overlaid`)."""
        laid = checks_red.overlaid(self.laid, self.changed)
        lacked = sorted(set(self.changed).difference(laid))
        return Red(
            ok=not any(test.problem for test in tests),
            at=now,
            digest=self.digest,
            inputs=self.found,
            tests=tests,
            without_a_test=self.without,
            run_without=tuple(lacked),
            setup=setups,
        )
