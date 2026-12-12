"""A test whose proof failed, one that passes on the base or does not start there, is neither
the base's nor the pass's, and keeps the check's own refusal (criterion 5 of
`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 1 (a) and question 10
of its talk): `polish.judged` refuses with `checks_red.failed` over those tests only, never with
`unheld`'s fix to take out a commit of the pass, and a test the base broke in the same run is
still on the landing's record."""

import pytest

from fakes.records import MOMENT
from lem.model.landing import checks_red, polish
from unit.landing.broke import (
    LINES,
    REFERENCE,
    SEATS,
    again,
    entry,
    run,
    said,
    tip_test,
)


@pytest.mark.parametrize(
    "base", [0, 127], ids=["passes-on-the-base", "no-start-on-the-base"]
)
def test_a_failed_proof_keeps_the_check_s_own_refusal(base: int) -> None:
    unproved = tip_test(3, LINES, branch=0, base=base)
    red = run(unproved)
    found = polish.judged(red, (), reference=REFERENCE, at=MOMENT)
    assert found.named == ()
    assert said(found.refusal) == said(checks_red.failed(red))
    assert found.refusal is not None
    assert found.refusal.fix != polish.unheld("").fix


def test_a_failed_proof_beside_a_base_s_test_names_only_the_proof() -> None:
    unproved = tip_test(3, LINES, branch=0, base=0)
    red = run(tip_test(1, SEATS, branch=1), unproved)
    found = polish.judged(red, (again(1, SEATS, 1),), reference=REFERENCE, at=MOMENT)
    assert found.named == (entry(1, SEATS),)
    assert said(found.refusal) == said(checks_red.failed(run(unproved)))
