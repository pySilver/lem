"""A criterion's test green at the polish pass's start and red at its end is the pass's fault,
as before (criterion 2 of `docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`,
task 1 (a) and question 10 of its talk): `polish.judged` refuses with `unheld`, whose fix takes
out a commit of the pass, and names no test of the pass on the landing's record. In a run with
tests of both kinds the refusal is the pass's, its why names the pass's tests first, then the
tests the base broke, then each test whose proof failed, and the base's tests are on record."""

from fakes.records import MOMENT
from lem.model.landing import polish
from unit.landing.broke import (
    LINES,
    REFERENCE,
    SEATS,
    WORDS,
    again,
    entry,
    run,
    tip_test,
)


def test_a_test_green_at_the_pass_s_start_is_the_pass_s() -> None:
    red = run(tip_test(1, SEATS, branch=0), tip_test(2, WORDS, branch=1))
    found = polish.judged(red, (again(2, WORDS, 0),), reference=REFERENCE, at=MOMENT)
    assert found.named == ()
    assert found.refusal is not None
    assert found.refusal.code == "criteria"
    assert found.refusal.fix == polish.unheld("").fix
    assert WORDS in found.refusal.why


def test_a_mixed_run_refuses_the_pass_first_and_keeps_the_base_s_tests() -> None:
    red = run(
        tip_test(1, SEATS, branch=1),
        tip_test(2, WORDS, branch=1),
        tip_test(3, LINES, branch=0, base=0),
    )
    runs = (again(1, SEATS, 1), again(2, WORDS, 0))
    found = polish.judged(red, runs, reference=REFERENCE, at=MOMENT)
    assert found.named == (entry(1, SEATS),)
    assert found.refusal is not None
    assert found.refusal.fix == polish.unheld("").fix
    why = found.refusal.why
    assert why.index(WORDS) < why.index(SEATS) < why.index(LINES)
