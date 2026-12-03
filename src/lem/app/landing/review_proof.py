"""What the review is told of the proof of the criteria on record, so that it judges whether each
test's failure on the base shows that the behavior the change adds is absent
(`prompts/review.md`, step 7): each test with its evidence, and the files laid over the base
that the branch changed, from git's diff of the run's own base and tip and the files of every
test line, the overlay the run made (`checks_red_places.laid`); no pattern of paths."""

from typing import TYPE_CHECKING

from lem.model.landing import checks_red, green_proof
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.records.red import Red, RedTest


class Proven(Frozen, frozen=True, kw_only=True):
    """One test of a criterion as the review is told of it: the criterion, its command, the
    files of its line, its exit on the base, the file that keeps the end of what it printed
    there (`printed`, None for a run of the release before), and the digest of its command,
    files and exit, which the review's verdict gives back (`green_proof.evidence`)."""

    criterion: int
    command: str
    files: tuple[str, ...] = ()
    on_base: int | None = None
    printed: str | None = None
    evidence: str


class Proof(Frozen, frozen=True, kw_only=True):
    """The proof on record as the review is told of it: each test, and the files laid over the
    base that the branch changed."""

    tests: tuple[Proven, ...] = ()
    overlaid: tuple[str, ...] = ()


def told(context: Context, test: RedTest) -> Proven:
    """One test as the review is told of it, its kept words by their path."""
    kept = test.base_output
    return Proven(
        criterion=test.criterion,
        command=test.command,
        files=test.files,
        on_base=test.on_base,
        printed=str(context.folder / kept) if kept else None,
        evidence=green_proof.evidence(test),
    )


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
