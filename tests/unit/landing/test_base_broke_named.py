"""A criterion's test red at the polish pass's end and red at the pass's start too is named as
broken by the base, not by the pass (criterion 1 of
`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 1 (a) and (d)):
`polish.judged` names it on the landing's record and refuses `base-broke`, whose why names the
test by its criterion and command, the reference commit and the base commit. A test that did not
start at both commits is the machine's, and keeps the check's own refusal."""

from fakes.records import MOMENT
from lem.model.landing import checks_red, polish
from unit.landing.broke import (
    LINES,
    REFERENCE,
    SEATS,
    WORDS,
    again,
    entry,
    run,
    said,
    tip_test,
)
from unit.landing.worlds import BASE

SHORT = 9


def test_a_test_red_at_the_pass_s_start_too_is_named_as_the_base_s() -> None:
    red = run(tip_test(1, SEATS, branch=1), tip_test(2, WORDS, branch=0))
    found = polish.judged(red, (again(1, SEATS, 1),), reference=REFERENCE, at=MOMENT)
    named = (entry(1, SEATS),)
    assert found.named == named
    assert said(found.refusal) == said(polish.base_broke(named))


def test_the_refusal_base_broke_names_each_test_the_reference_and_the_base() -> None:
    named = (entry(1, SEATS), entry(3, LINES))
    refusal = polish.base_broke(named)
    assert refusal.code == "base-broke"
    for one in named:
        assert f"criterion {one.criterion}" in refusal.why
        assert one.command in refusal.why
    assert REFERENCE[:SHORT] in refusal.why
    assert BASE[:SHORT] in refusal.why


def test_a_test_that_starts_at_neither_commit_is_the_machine_s() -> None:
    red = run(tip_test(3, LINES, branch=127, base=127))
    found = polish.judged(red, (again(3, LINES, 127),), reference=REFERENCE, at=MOMENT)
    assert found.named == ()
    assert said(found.refusal) == said(checks_red.failed(red))
