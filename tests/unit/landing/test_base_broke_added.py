"""A repair of a test Lem named as broken by the base may add a file to the test's line (criterion 6
of `docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 1 (c), and question 6
of its talk): `polish_plan.opened`, the unit the change adds, takes a plan whose one change is a
new file on the named test's line as no change of the contract, and opens that file."""

from lem.model.landing import polish_plan
from unit.landing.broke import MOVED, PLAN, SEAT_LINE, SEATS, START, entry


def test_a_new_file_on_a_named_test_s_line_is_opened_with_the_plan() -> None:
    tip = START.replace(SEAT_LINE, f"{SEAT_LINE}, `{MOVED}`")
    assert polish_plan.opened(START, tip, (entry(1, SEATS),), PLAN) == (MOVED,)
