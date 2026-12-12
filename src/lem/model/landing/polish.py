"""`polish`: the standard track's polish pass, and its check when it is done (`landing.md` C,
row 3; `land.cmd_polish` on `main`; `stages/polish.md`).

The pass reads the task's own commits and fixes what they left around them; it changes no
behavior. What it may not change is the task's contract: the files of the criteria's tests and
the plan that names them, save the tests Lem named as broken by the base, which the landing's
repair builder repairs. Its start keeps the tip it starts at, so that a run cut off, or a
second start, never takes the builder's first commits for the task's own. A red run of the
criteria at its end is judged by kind (`judged`): a test red at the pass's start too is the
base's, not the pass's.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.landing import checks_red, polish_kinds, polish_plan
from lem.records.landing.record import Landing
from lem.records.landing.start import BaseBroken

if TYPE_CHECKING:
    from collections.abc import Sequence

    from lem.records.base import Moment
    from lem.records.criterion import Criterion
    from lem.records.record import Record
    from lem.records.red import Red, RedTest

SHORT = 9
# The backlog's one place in a repository (`land.backlog_of` on `main`).
BACKLOG = "docs/backlog"
# The refusal of a red run whose tests the base broke, and not the polish pass.
BASE_BROKE = "base-broke"


def small(record: Record) -> Refusal | None:
    """The fast track has no polish pass."""
    shape = record.task.shape
    if shape is not None and shape.track == "full":
        return None
    slug = record.task.slug
    return Refusal(
        "fast-track",
        "the fast track has no polish pass: its builder judged what it saw outside the change "
        "by the bar of rule 6 of the builder's standing rules, in commits of its own, and the "
        "review reads every line of it",
        f"`lem land checks {slug}` is the next step",
    )


def frozen(
    record: Record, *, start: str | None = None, tip: str | None = None
) -> tuple[str, ...]:
    """What the pass may not change: each file that holds a criterion's test, and the plan.
    A test Lem named as broken by the base during this pass (`current`) leaves out the files
    its entry keeps; given the plan's texts at the pass's start and at the tip, a plan whose
    one change is files added to the line of a named test is left out too, with each added
    file that was no file of a criterion's test at the start (`polish_plan.opened`)."""
    plan = record.task.plan
    added = plan_opened(record, start, tip)
    opened = {name for entry in current(record) for name in entry.files}
    opened.update(added or ())
    kept = tuple(sorted(contract_of(record) - opened))
    if plan is None or added is not None:
        return kept
    return (*kept, plan.path)


def plan_opened(
    record: Record, start: str | None, tip: str | None
) -> tuple[str, ...] | None:
    """The files a plan whose one change is files added to a named test's line opens; None
    when the plan stays frozen, or when no texts of it were given."""
    plan = record.task.plan
    if plan is None or start is None or tip is None:
        return None
    return polish_plan.opened(start, tip, current(record), plan.path)


def current(record: Record) -> tuple[BaseBroken, ...]:
    """The tests Lem named as broken by the base during the polish pass on record: each entry
    named at its start or later (`Polished.at`, which keeps the pass's start until `--done`
    keeps it done, and which a rebase during the pass leaves as it is). A test named in an
    earlier pass of the landing, green since its repair, is frozen again (decision 16 of the
    task base-broken-criteria-tests-get-repaired). The clock keeps whole seconds: an entry
    named in the second the pass started counts as named during it, since the steps that name
    one and start a pass are two calls of `lem`, and no pass starts while a step names one."""
    landing = record.landing or Landing()
    polished = landing.polished
    if polished is None:
        return ()
    return tuple(entry for entry in landing.base_broken if entry.at >= polished.at)


def contract_of(record: Record) -> set[str]:
    """Each file that holds a test of the task's criteria."""
    tests = record.task.criteria.criteria
    return {name for criterion in tests for name in test_files(criterion)}


def test_files(criterion: Criterion) -> set[str]:
    """The files that hold one criterion's tests."""
    return {name for test in criterion.tests for name in test.files}


def unstarted(record: Record, *, clean: bool) -> Refusal | None:
    """`--done` with no pass started, with the pass done already, or with changes nobody
    committed in the worktree."""
    slug = record.task.slug
    polish = (record.landing or Landing()).polished
    if not clean:
        return Refusal(
            "dirty",
            "the task's worktree has changes nobody committed",
            "the polish builder commits them or removes them, then `--done` runs again",
        )
    if polish is None:
        return Refusal(
            "not-started",
            "no polish pass started for this landing",
            f"`lem land polish {slug}` starts it and prints what its builder gets",
        )
    if polish.after is None:
        return None
    after = polish.after[:SHORT]
    return Refusal(
        "done",
        f"the polish pass of this landing is done already, at {after}",
        "a builder of the landing after it has the same list in its brief",
    )


def rewritten(before: str, slug: str) -> Refusal:
    """The branch no longer holds the tip the pass started at: something else than `base`
    rewrote the task's commits, or a run of `base` that did not record its rebase."""
    short = before[:SHORT]
    return Refusal(
        "rewritten",
        f"the branch no longer holds {short}, the tip the polish pass started at: "
        "something else than `lem land base` rewrote the task's commits after the pass "
        "started, or a run of `lem land base` did not record its rebase (a stop cut it "
        "between its rebase and its record, or an older release of Lem made it)",
        "put the branch back on its own commits (git reflog names them), then "
        f"`lem land next {slug}` names the step that is due",
    )


def kept_back(touched: tuple[str, ...]) -> Refusal | None:
    """The pass changed the contract: each file with the commits that changed it."""
    if not touched:
        return None
    listed = "; ".join(touched)
    return Refusal(
        "frozen",
        f"the polish pass changed what it may not: {listed}. A criterion's test and the plan "
        "are the task's contract, and the pass changes no behavior",
        "a builder reverts those commits (`git revert`), and this step runs again",
    )


def unheld(why: str) -> Refusal:
    """After the pass, the tests of the criteria do not hold."""
    return Refusal(
        "criteria",
        f"after the polish pass the tests of the criteria do not hold: {why}",
        "the pass changes no behavior: a builder finds the commit of the pass that broke it "
        "and takes it out, and this step runs again",
    )


@dataclass(frozen=True, slots=True)
class Judged:
    """A red run judged by kind: the tests Lem names as broken by the base, which go on the
    landing's record whatever the refusal, and the refusal of the run (None when it holds)."""

    named: tuple[BaseBroken, ...]
    refusal: Refusal | None


def judged(red: Red, again: Sequence[RedTest], *, reference: str, at: Moment) -> Judged:
    """The run `red` at the tip, with its tests that fail on the branch run again at
    `reference` (`again`), judged: a run with a test of the pass refuses `unheld`, whose why
    names the pass's tests, then the base's, then each whose proof failed; with none, a test
    whose proof failed keeps the check's own refusal over those tests only; a run whose red
    tests are all the base's refuses `base-broke`."""
    kinds = polish_kinds.kinds_of(red, again)
    named = tuple(
        BaseBroken(
            criterion=test.criterion,
            command=test.command,
            files=test.files,
            base=red.inputs.base,
            reference=reference,
            tip=red.inputs.tip,
            at=at,
        )
        for test in kinds.base
    )
    if kinds.passes:
        return Judged(named=named, refusal=unheld(mixed(kinds, reference)))
    if kinds.unproved:
        alone = replace(red, tests=kinds.unproved)
        return Judged(named=named, refusal=checks_red.failed(alone))
    if named:
        return Judged(named=named, refusal=base_broke(named))
    return Judged(named=named, refusal=checks_red.failed(red))


def mixed(kinds: polish_kinds.Kinds, reference: str) -> str:
    """The why of `unheld` in a run with a test of the pass: each test of the pass with its
    problem, then each the base broke, then each whose proof failed with its problem."""
    short = reference[:SHORT]
    said = [
        f"criterion {one.criterion}: `{one.command}` {one.problem}"
        for one in kinds.passes
    ]
    said.extend(
        f"criterion {one.criterion}: `{one.command}` fails at {short} too, so the base "
        "broke it and not the pass"
        for one in kinds.base
    )
    said.extend(
        f"criterion {one.criterion}: `{one.command}` {one.problem}"
        for one in kinds.unproved
    )
    return "; ".join(said)


def base_broke(named: Sequence[BaseBroken]) -> Refusal:
    """The tests of the criteria that fail on the branch fail at the commit they ran at again
    too: the base broke them, and not the polish pass."""
    listed = "; ".join(broke_line(one) for one in named)
    return Refusal(
        BASE_BROKE,
        "the base broke these tests of the criteria, and not the polish pass: each fails on "
        f"the branch and at the commit it ran at again too: {listed}",
        "the landing's repair builder repairs only these tests, so that each tests its "
        "criterion again on this base, and this step runs again",
    )


def broke_line(one: BaseBroken) -> str:
    """One test the base broke as `base_broke` names it."""
    reference = one.reference[:SHORT]
    base = one.base[:SHORT]
    test = f"criterion {one.criterion}, `{one.command}`"
    return f"{test}, fails at {reference} too, on the base {base}"
