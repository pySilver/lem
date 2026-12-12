"""The repair of a criterion's test that the base broke takes the landing's repair loop
(criterion 3 of `docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 2, and
question 11 of its talk): when `lem land polish --done` named a test the base broke, the pass is
not done and no run of the checks is on record, and the repair limit still takes the landing, so
that `lem land checks SLUG --repair-limit` blocks it after two builders could not repair it."""

from lem.model.landing import repair_limit
from unit.landing.broke import SEATS, entry, polishing


def test_the_repair_limit_takes_a_pass_whose_done_named_a_test_the_base_broke() -> None:
    assert repair_limit.allowed(polishing(entry(1, SEATS)))
    assert not repair_limit.allowed(polishing())
