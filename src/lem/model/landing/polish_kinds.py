"""The kinds of the red tests of a run of the criteria, once the tests that fail on the branch ran
again at a commit before it (`polish.judged`; task 1 (a) of
`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`).

A test that fails on the branch and passes at the reference is the pass's, as before. One that
fails at the reference too is the base's, except when it did not start at the reference (exit
126 or 127 there): at both commits that is the machine's, and it keeps the check's own refusal,
whose words name `checks.setup`; at the reference alone it tells nothing of the base, and the test
is the pass's, as before the run again. A test that passes on the branch and still has a problem
(it passes on the base, or does not start there) failed its proof, and is neither the base's nor
the pass's. A test that fails on the branch and did not run again is the pass's, as every red
test was before the run again.
"""

import enum
from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.model.landing.checks_red import NOT_STARTED

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from lem.records.red import Red, RedTest

type Key = tuple[int, str]


class Kind(enum.Enum):
    """Whose a red test is: the polish pass's, the base's, or neither, since its proof
    failed or it did not start at both commits."""

    POLISH = enum.auto()
    BASE = enum.auto()
    PROOF = enum.auto()


@dataclass(frozen=True, slots=True)
class Kinds:
    """The red tests of a run by kind, each in the run's order: the pass's, the base's, and
    those whose proof failed or that did not start at both commits."""

    passes: tuple[RedTest, ...] = ()
    base: tuple[RedTest, ...] = ()
    unproved: tuple[RedTest, ...] = ()


def kinds_of(red: Red, again: Sequence[RedTest]) -> Kinds:
    """The red tests of `red`, the run at the tip, by kind; `again` holds the run of its tests
    that fail on the branch, made again at the reference, each matched by its criterion and
    command, with its exit there as `on_branch`."""
    exits = {(test.criterion, test.command): test.on_branch for test in again}
    found: dict[Kind, list[RedTest]] = {kind: [] for kind in Kind}
    for test in red.tests:
        if test.problem is not None:
            found[kind_of(test, exits)].append(test)
    return Kinds(
        passes=tuple(found[Kind.POLISH]),
        base=tuple(found[Kind.BASE]),
        unproved=tuple(found[Kind.PROOF]),
    )


def kind_of(test: RedTest, exits: Mapping[Key, int | None]) -> Kind:
    """The kind of one test with a problem, from its exits at the tip and at the reference."""
    if not test.on_branch:
        return Kind.PROOF
    again = exits.get((test.criterion, test.command))
    if not again:
        return Kind.POLISH
    if again in NOT_STARTED:
        return Kind.PROOF if test.on_branch in NOT_STARTED else Kind.POLISH
    return Kind.BASE
