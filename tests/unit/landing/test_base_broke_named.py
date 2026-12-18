"""A criterion's test red at the polish pass's end and red at the pass's start too is named as
broken by the base, not by the pass (criterion 1 of
`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 1 (a) and (d)):
`polish.judged` names it on the landing's record and refuses `base-broke`, whose why names the
test by its criterion and command, the reference commit and the base commit. A test that did not
start at both commits is the machine's, and keeps the check's own refusal. A test that did not
start at the reference alone, or that the plan there does not hold, says nothing of the base: it
is not named (`base_broken.line_at`)."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.model.criteria.read import sheet_of
from lem.model.landing import base_broken, checks_red, polish
from unit.landing.broke import (
    LINES,
    PLAN,
    REFERENCE,
    SEAT_FILES,
    SEATS,
    START,
    WORDS,
    again,
    entry,
    run,
    said,
    tip_test,
)
from unit.landing.worlds import BASE

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.kernel.errors import Refusal
    from lem.records.landing.start import BaseBroken
    from lem.records.red import Red, RedTest

SHORT = 9


def the_base_s(_red: Red, named: tuple[BaseBroken, ...]) -> Refusal | None:
    """The refusal `base-broke` of the tests Lem named."""
    return polish.base_broke(named)


def the_check_s(red: Red, _named: tuple[BaseBroken, ...]) -> Refusal | None:
    """The check's own refusal of the run."""
    return checks_red.failed(red)


@pytest.mark.parametrize(
    ("tests", "rerun", "named", "refusal"),
    [
        pytest.param(
            (tip_test(1, SEATS, branch=1), tip_test(2, WORDS, branch=0)),
            again(1, SEATS, 1),
            (entry(1, SEATS),),
            the_base_s,
            id="red-at-the-pass-s-start-too-is-the-base-s",
        ),
        pytest.param(
            (tip_test(3, LINES, branch=127, base=127),),
            again(3, LINES, 127),
            (),
            the_check_s,
            id="starts-at-neither-commit-is-the-machine-s",
        ),
        pytest.param(
            (tip_test(1, SEATS, branch=1),),
            again(1, SEATS, 127),
            (),
            "criteria",
            id="did-not-start-at-the-reference-is-not-named",
        ),
    ],
)
def test_a_red_test_is_named_as_the_base_s_only_when_red_at_the_pass_s_start_too(
    tests: tuple[RedTest, ...],
    rerun: RedTest,
    named: tuple[BaseBroken, ...],
    refusal: Callable[[Red, tuple[BaseBroken, ...]], Refusal | None] | str,
) -> None:
    red = run(*tests)
    found = polish.judged(red, (rerun,), reference=REFERENCE, at=MOMENT)
    assert found.named == named
    if isinstance(refusal, str):
        assert found.refusal is not None
        assert found.refusal.code == refusal
    else:
        assert said(found.refusal) == said(refusal(red, named))


def test_the_refusal_base_broke_names_each_test_the_reference_and_the_base() -> None:
    named = (entry(1, SEATS), entry(3, LINES))
    refusal = polish.base_broke(named)
    assert refusal.code == "base-broke"
    for one in named:
        assert f"criterion {one.criterion}" in refusal.why
        assert one.command in refusal.why
    assert REFERENCE[:SHORT] in refusal.why
    assert BASE[:SHORT] in refusal.why


def test_a_test_the_plan_at_the_reference_does_not_hold_does_not_run_again() -> None:
    criteria = sheet_of(START, PLAN).criteria
    line = base_broken.line_at(tip_test(1, SEATS, branch=1), criteria)
    assert line is not None
    assert line.files == SEAT_FILES
    added = tip_test(1, SEATS, branch=1)
    assert (
        base_broken.line_at(replace(added, command="sh tests/new.sh"), criteria) is None
    )
    assert base_broken.line_at(replace(added, criterion=2), criteria) is None
