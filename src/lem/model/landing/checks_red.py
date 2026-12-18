"""The rules of the check that each criterion's tests pass on the branch and fail on the base
(`criteria.needs_serial`, `unstarted` and `cmd_red` on `main`).

Which test runs under the serial lock (`Command`), the tests and the criteria without one, the
files laid over the base that carry the branch's change there (`overlaid`), what went wrong with
a test from its two exits, and the refusals of a run that may not start or did not hold. No
rule here knows a language, a test runner or where a project keeps its tests: whether a failure
on the base shows that the change is absent is the review's judgment (`green_proof.py`). The
facts come in as arguments: the app runs git and the tests.
"""

import contextlib
import posixpath
import shlex
from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.records.red import Inputs, Red, RedTest, WithoutTest

if TYPE_CHECKING:
    from collections.abc import Collection, Iterable, Sequence

    from lem.records.criterion import Criterion

# The exits of a shell whose command could not start: found and not run, and not found. They
# are the shell's own, whatever the command starts.
NOT_STARTED = frozenset((126, 127))
CODE = "criteria"
# The problem of a test that passes on the base too, and what it says of the files of the test
# lines that the branch changed, which carried the change onto the base (`overlaid`).
PASSED = "passes on the base commit too, so it does not test the change"
CARRIED = (
    "{0}. The branch changed these files of the test lines, and they were laid over the base "
    "commit: {1}. A file among them that carries the change and not the test comes off its "
    "line; a test that lives in a file with the change goes into a file of its own, or the "
    "criterion says `- no test: REASON`"
)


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


def overlaid(laid: Iterable[str], changed: Collection[str]) -> tuple[str, ...]:
    """The files of the test lines laid over the base that the branch changed (`changed`, as
    git names them): they carry the change onto the base, for every test of the run. Each is
    given once, in its normal form, as git reads and names it (`./a` and `t/../a` are `a`), so
    that two lines that write one file in two ways name it once, and a file the run laid is
    never among those it lacked (`Red.run_without`). The records keep each line as it is
    written."""
    normal = {posixpath.normpath(name) for name in laid}
    return tuple(sorted(normal.intersection(changed)))


def problem_of(
    green: int,
    red: int,
    carried: Sequence[str] = (),
    output: str | None = None,
) -> str | None:
    """What went wrong with one test from its exit on the branch (`green`) and on the base
    (`red`), the files that carried the change onto the base (`overlaid`), and the file that
    keeps what it printed on the branch; None when it holds."""
    if green:
        kept = f"; what it printed is in {output}" if output else ""
        return (
            f"fails in a fresh worktree of the branch (exit {green}{kept}). If it passes in "
            "the task's worktree, it needs something a fresh one lacks: put the commands that "
            "make it into checks.setup of .lem/settings.toml"
        )
    if not red:
        named = ", ".join(carried)
        return CARRIED.format(PASSED, named) if carried else PASSED
    if red not in NOT_STARTED:
        return None
    return (
        f"does not start on the base commit (exit {red}), so its failure there proves "
        "nothing. If what the base lacks is a file of the test, name it on the test line; "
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
            f"criterion {untested[0]} names no test and no reason for none: a criterion gets "
            "a test only when its change could break silently something one of the "
            "project's topics names (`flow.topics` in `.lem/settings.toml` of the main "
            "checkout) or a compatibility rule that the project's `AGENTS.md` names, or when "
            "it is the one journey of a main path, and a new test only for a break that no "
            "test on the base catches; every other criterion says why it has none",
            f"add one line under it in {held_in}: when it reaches a topic, that rule or a "
            "main path, `- no test: caught by NAME in `FILE`, run with `COMMAND`` when NAME, "
            "a test on the base, fails on its code broken in a throwaway copy of the branch, "
            "else `- test: `COMMAND` in `FILE``; otherwise `- no test: REASON`, the reason "
            "why it reaches none, or why no test can hold it",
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
    None when it holds. Its reader repairs the test or its line under the criterion as the stage
    that runs the check says (in the build, a tester's test that passes on the base or does not
    start there goes to the tester's repair run; the fast track's builder and a builder of the
    landing repair the test themselves), then runs the check again: the check is never edited
    to pass."""
    bad = next((test for test in red.tests if test.problem), None)
    # The runner sets ok exactly when no test has a problem.
    if red.ok or bad is None:  # pragma: no mutate
        return None
    return Refusal(
        CODE,
        f"criterion {bad.criterion}: `{bad.command}` {bad.problem}",
        "repair the test or its line under the criterion as the stage that runs this check "
        "says, then run the check again; the check is never edited to pass",
    )
