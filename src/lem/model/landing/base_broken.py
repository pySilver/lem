"""The tests of the criteria the base broke, after the polish pass: which tests of a red run run
again, at which commit the checks run them again, how the checks judge them, and the landing's
list they go on (task 2 of `docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`,
criterion 7 and questions 3 and 5 of its talk).

`lem land polish --done` runs a red test again at the pass's start (`polish.judged`). The checks
run it again at the pass's end, `Polished.after`, which `base_polish.carried` renamed at each
rebase, and only when that tells the base from the change: a rebase, or a builder's resolution of
a conflict, moved the branch onto a new base after the pass ended, or the pass made no commit, so
that `--done` ran no test and the checks' run is the first after the pass. With neither, a red
test of the checks keeps today's refusal, whatever made it red. A fast-track task has no pass,
and keeps today's refusal too. At either commit, a test runs again only when the plan there holds
its line (`line_at`) and each file of that line is a file there: a test the change added since
cannot fail there for the base's reason.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import checks_red, polish, polish_kinds
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Sequence

    from lem.records.base import Moment, Sha
    from lem.records.criterion import Criterion, CriterionTest
    from lem.records.landing.start import BaseBroken
    from lem.records.record import Record
    from lem.records.red import Red, RedTest


def failing(red: Red) -> tuple[RedTest, ...]:
    """The tests of `red` that fail on the branch: the ones that run again at the reference.
    A test that passes on the branch and still has a problem failed its proof, which no run
    at another commit changes."""
    return tuple(
        test for test in red.tests if test.problem is not None and test.on_branch
    )


def line_at(test: RedTest, criteria: Sequence[Criterion]) -> CriterionTest | None:
    """The test line of `test`'s criterion that holds its command in `criteria`, the plan's
    criteria at the commit it would run again at; None when no line there holds it, as for a
    test the change added after that commit."""
    lines = (
        line
        for criterion in criteria
        if criterion.number == test.criterion
        for line in criterion.tests
        if line.command == test.command
    )
    return next(lines, None)


def reference(record: Record) -> Sha | None:
    """The commit the checks run a red test again at: the polish pass's end, when the pass is
    done and on record and a base step moved the branch onto a new base after it ended
    (`based.at` the same second as the pass's end or later, and `moved`), or when the pass
    made no commit, so ran no test at `--done`. None when the rule does not run: no pass, a
    pass not done, or neither of the two."""
    landing = record.landing or Landing()
    polished = landing.polished
    if polished is None or polished.after is None:
        return None
    based = landing.based
    later = based is not None and based.at >= polished.at
    if later and moved(landing):
        return polished.after
    if polished.run is None:
        return polished.after
    return None


def moved(landing: Landing) -> bool:
    """Whether the newest base step moved the branch onto a new base: its rebase changed the
    tip, or it took a builder's resolution of a conflict, which it records with the tip as it
    found it (`base.judged`): the resolution is done, and its tip is the step's."""
    based = landing.based
    if based is None:
        return False
    found = landing.resolution
    resolved = (
        found is not None and found.after != found.before and found.after == based.tip
    )
    return based.tip != based.before or resolved


def judged(
    red: Red, again: Sequence[RedTest], *, reference: Sha, at: Moment
) -> polish.Judged:
    """The red run of the checks judged as `--done` judges one (`polish.judged`), with one
    difference: a test green at the reference is the change's, and no commit of the pass is
    to take out, so a run with one keeps the check's own refusal over all its tests, as
    today. The tests the base broke go on the record whatever the refusal."""
    found = polish.judged(red, again, reference=reference, at=at)
    if polish_kinds.kinds_of(red, again).passes:
        return polish.Judged(named=found.named, refusal=checks_red.failed(red))
    return found


def listed(record: Record, *, named: Sequence[BaseBroken]) -> Record:
    """The record with `named` on the landing's list of the tests the base broke: an entry of
    the same criterion and command gives its place to the newer one, so that the list holds
    one entry for each test, as Lem named it last, but with the files Lem first named it with.
    A repair may grow the test's line, and the record takes the grown line: the files of a
    later naming would then hold each file the repair added, another criterion's test too,
    and the freeze of the next `--done` would open them (`polish.frozen`)."""
    landing = record.landing or Landing()
    keys = {(entry.criterion, entry.command) for entry in named}
    kept = tuple(
        entry
        for entry in landing.base_broken
        if (entry.criterion, entry.command) not in keys
    )
    newer = tuple(first_files(landing, entry) for entry in named)
    changed = replace(landing, base_broken=(*kept, *newer))
    return replace(record, landing=changed)


def first_files(landing: Landing, entry: BaseBroken) -> BaseBroken:
    """`entry` with the files of the landing's first entry of the same criterion and command,
    as Lem first named that test; `entry` itself when it names it for the first time."""
    key = (entry.criterion, entry.command)
    earlier = (
        one.files for one in landing.base_broken if (one.criterion, one.command) == key
    )
    return replace(entry, files=next(earlier, entry.files))
