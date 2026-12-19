"""What the review is told of the proof of the criteria on record, so that it judges whether each
test's failure on the base shows that the behavior the change adds is absent
(`prompts/review.md`, step 7), and whether it ran on the branch at all: each test with its
evidence, the ends of what it printed on both sides and all of a long pass on the branch, and
the files laid over the base that the branch changed, from git's diff of the run's own base and
tip and the files of every test line, the overlay the run made (`checks_red_places.laid`); no
pattern of paths."""

from typing import TYPE_CHECKING

from lem.model.landing import checks_red, green_proof
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.records.red import Red, RedTest


class Proven(Frozen, frozen=True, kw_only=True):
    """One test as the review is told of it: the criterion, its command and files, its exit on
    the base, the files of the end of what it printed there (`printed`) and on the branch
    (`branch_printed`), the file of all it printed on the branch when a pass there ran past
    that end (`branch_whole`, for a short read of changed output), each None when the run kept
    none, and its evidence, which the verdict gives back (`green_proof.evidence`)."""

    criterion: int
    command: str
    files: tuple[str, ...] = ()
    on_base: int | None = None
    printed: str | None = None
    branch_printed: str | None = None
    branch_whole: str | None = None
    evidence: str


class Proof(Frozen, frozen=True, kw_only=True):
    """The proof on record as the review is told of it: each test, and the files laid over the
    base that the branch changed."""

    tests: tuple[Proven, ...] = ()
    overlaid: tuple[str, ...] = ()


def told(context: Context, test: RedTest) -> Proven:
    """One test as the review is told of it, its kept words of each side by their path."""
    return Proven(
        criterion=test.criterion,
        command=test.command,
        files=test.files,
        on_base=test.on_base,
        printed=path_of(context, test.base_output),
        branch_printed=path_of(context, test.branch_output),
        branch_whole=path_of(context, test.branch_whole),
        evidence=green_proof.evidence(test),
    )


def path_of(context: Context, kept: str | None) -> str | None:
    """The absolute path of a file of the task's folder that a run kept; None for none."""
    return str(context.folder / kept) if kept else None


def overlaid(context: Context, red: Red) -> tuple[str, ...]:
    """The files laid over the base that the branch changed (`checks_red.overlaid`, the rule
    the run's refusal of a test that passes on the base names them by): those files carried the
    change onto the base, for every test of the run."""
    laid = (name for test in red.tests for name in test.files)
    stat = context.ports.git.diff_stat(
        context.worktree, red.inputs.base, red.inputs.tip
    )
    return checks_red.overlaid(laid, frozenset(stat.paths))


def proven(context: Context) -> Proof:
    """Each test of the proof on record, one time for each evidence (the same line two times
    under one criterion is one question), and the files of its overlay the branch changed;
    nothing when no run with a test is on record."""
    red = context.record.task.criteria.red
    if red is None or not red.tests:
        return Proof()
    asked = {green_proof.evidence(test): test for test in red.tests}
    tests = tuple(told(context, test) for test in asked.values())
    return Proof(tests=tests, overlaid=overlaid(context, red))
