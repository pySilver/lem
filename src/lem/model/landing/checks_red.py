"""The rules of the check that each criterion's tests pass on the branch and fail on the base
(`criteria.needs_serial`, `unstarted`, `shell_script`, `python_script` and `cmd_red` on `main`).

Which test runs under the serial lock and which script file it starts (`Command`, with the
grammar of `checks_red_args.py`), the tests and the criteria without one, what went wrong with a
test from its two exits, the refusals of a run that may not start or did not hold, and the
refusal of a test line that names a file of the change which is no test (`only_tests`). The
facts come in as arguments: the app runs git and the tests.
"""

import contextlib
import posixpath
import shlex
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing import checks_red_args
from lem.model.landing.bar_lines import INLINE_TESTS, TEST_FILE
from lem.records.red import Inputs, Red, RedTest, WithoutTest

if TYPE_CHECKING:
    from collections.abc import Collection, Sequence

    from lem.records.criterion import Criterion

# The exits of a shell whose command could not start: found and not run, and not found.
NOT_STARTED = frozenset((126, 127))
CODE = "criteria"


@dataclass(frozen=True, slots=True)
class Command:
    """A line for the shell, a test's command or a line of `checks.serial`, read as its words."""

    line: str

    def words(self) -> list[str]:
        """The line's words as the shell splits them; none for a line it cannot split."""
        found: list[str] = []
        with contextlib.suppress(ValueError):
            found = shlex.split(self.line)
        return found

    def needs_serial(self, serial: Sequence[str]) -> bool:
        """Whether the test belongs to a suite that needs the machine to itself: its command
        starts with the words of one of `checks.serial` (`starts`)."""
        words = self.words()
        return any(Command(line).starts(words) for line in serial)

    def starts(self, words: Sequence[str]) -> bool:
        """Whether a command's words start with this line's words, the last of which may also
        be a folder of the test's path (`sh tests/e2e` holds `sh tests/e2e/export.sh`). Words,
        so that a test's own file after the suite's command still counts, and `npx playwright`
        never matches `npx play`."""
        own = self.words()
        if not own or len(words) < len(own):
            return False
        size = len(own) - 1
        word = words[size]
        folder = "".join((own[-1].rstrip("/"), "/"))
        inside = word == own[-1] or word.startswith(folder)
        return inside and words[:size] == own[:size]

    def script(self) -> str | None:
        """The script file the command starts a shell or Python on; None when it starts none.
        Its exit does not say whether the file was there: bash ends `sh FILE` with no FILE
        with 127, dash with 2, and Python with 2, which an assertion's exit may be too."""
        words = self.words()
        if not words:
            return None
        program = PurePosixPath(words[0]).name
        if program in checks_red_args.SHELLS:
            return checks_red_args.SHELL_ARGS.script(words[1:])
        if checks_red_args.PYTHON.fullmatch(program):
            return checks_red_args.PYTHON_ARGS.script(words[1:])
        return None

    def script_files(self) -> tuple[str, ...]:
        """The files of which one is enough for the script to be there; none when the command
        starts no script. A shell runs only a file. Python also runs a folder that holds a
        `__main__.py`, as the command line's docs say of `<script>` (a zip is a file already):
        `python3 -I -B tests` runs `tests/__main__.py`, checked on 2026-11-28."""
        name = self.script()
        if name is None:
            return ()
        if checks_red_args.PYTHON.fullmatch(PurePosixPath(self.words()[0]).name):
            return (name, str(PurePosixPath(name, checks_red_args.MAIN)))
        return (name,)


def tests_of(criteria: Sequence[Criterion]) -> tuple[RedTest, ...]:
    """Each test of the criteria, in order, as its outcome will name it, before it ran."""
    return tuple(
        RedTest(criterion=each.number, command=test.command, files=test.files)
        for each in criteria
        for test in each.tests
    )


def without_of(criteria: Sequence[Criterion]) -> tuple[WithoutTest, ...]:
    """Each criterion that names no test, and why."""
    return tuple(
        WithoutTest(criterion=each.number, why=each.no_test)
        for each in criteria
        if each.no_test is not None
    )


def problem_of(
    green: int, red: int, lacked: str | None, output: str | None = None
) -> str | None:
    """What went wrong with one test from its exit on the branch (`green`) and on the base
    (`red`), the script file it starts that the base lacked, and the file that keeps what it
    printed on the branch; None when it holds."""
    if green:
        kept = f"; what it printed is in {output}" if output else ""
        return (
            f"fails in a fresh worktree of the branch (exit {green}{kept}). If it passes in "
            "the task's worktree, it needs something a fresh one lacks: put the commands that "
            "make it into checks.setup of .lem/settings.toml"
        )
    if not red:
        return (
            "passes on the base commit too, so it does not test the change. Name only the "
            "test files and the test helpers on its line, never a source file the branch "
            "changed: laid over the base commit, that file carries the change there"
        )
    if red not in NOT_STARTED and lacked is None:
        return None
    missing = f": its script file {lacked} is not on the base commit" if lacked else ""
    return (
        f"does not start on the base commit (exit {red}{missing}), so its failure there "
        "proves nothing. If what the base lacks is a helper of the test, name it among the "
        "criterion's files, at a test's path, and never a source file the branch changed; "
        "if what is absent is the change itself, make the test fail on it and not stop "
        "before it"
    )


def precondition(
    criteria: Sequence[Criterion], dirty: str, found: Inputs, onto: str, *, fast: bool
) -> Refusal | None:
    """Why the run may not start: a criterion with neither a test nor a reason for none,
    changes nobody committed, or a branch with no commit beyond the base; None when it may."""
    untested = [each.number for each in criteria if not each.tests and not each.no_test]
    held_in = "the criteria.md of the task on the fast track" if fast else "the plan"
    if untested:
        return Refusal(
            CODE,
            f"criterion {untested[0]} names no test: every criterion is held by a test at "
            "the end of a build",
            f"add `- test: `COMMAND` in `FILE`` under it in {held_in}, or `- no test: "
            "REASON` when no test can hold it",
        )
    if dirty:
        return Refusal(
            CODE,
            f"the worktree has changes nobody committed:\n{dirty}",
            "commit them or remove them: this check runs what the branch holds, and they "
            "are not in it",
        )
    if found.base == found.tip:
        return Refusal(
            CODE,
            f"the branch has no commit beyond {onto}, so there is no change for a test to "
            "hold",
            "commit the change on the branch, then run the check again",
        )
    return None


def failed(red: Red) -> Refusal | None:
    """The refusal of a run that did not hold, in the words of its first test with a problem;
    None when it holds. A builder repairs the test or the plan: the check is never edited to
    pass."""
    bad = next((test for test in red.tests if test.problem), None)
    # The runner sets ok exactly when no test has a problem.
    if red.ok or bad is None:  # pragma: no mutate
        return None
    return Refusal(
        CODE,
        f"criterion {bad.criterion}: `{bad.command}` {bad.problem}",
        "a builder repairs the test or the plan, and runs the check again; the check is "
        "never edited to pass",
    )


def only_tests(
    criteria: Sequence[Criterion], changed: Collection[str]
) -> Refusal | None:
    """Why the criteria's test lines may not stand: one names a file the branch changed whose
    path is not a test's (`TEST_FILE`), which the check lays over the base commit with the
    change in it, so that the test passes there too; None when each named file is a test's or
    one the branch did not change. `changed` holds the paths as git names them. A named file
    is read in its normal form first, as git reads it (`./a` and `t/../a` are `a`), and the
    refusal names it as the line writes it. A file whose language may keep a unit test in its
    source (`INLINE_TESTS`) is refused too, and its fix says where such a test goes; the fix
    for any other file says to move it to a test's path when it is the test itself, a new
    script, which removed from the line would be absent on the base commit."""
    found = next(
        (
            (test.criterion, written)
            for test in tests_of(criteria)
            for written in test.files
            if posixpath.normpath(written) in changed
            and not TEST_FILE.search(posixpath.normpath(written))
        ),
        None,
    )
    if found is None:
        return None
    number, name = found
    tail = (
        f"; when the test is in {name}, move it into a test file, since the file laid over "
        "the base commit carries the change"
        if PurePosixPath(name).suffix in INLINE_TESTS
        else f"; when {name} is the test itself, move it to a test's path and name it there"
    )
    return Refusal(
        CODE,
        f"criterion {number}: its test line names {name}, a file the branch changed whose "
        "path is not a test's: laid over the base commit, it carries the change there, and "
        "the test passes on the base too",
        f"remove {name} from the test line of criterion {number}, and name only test files "
        f"and test helpers there{tail}",
    )
