"""A repair of a test Lem named as broken by the base may change the test's files and a file it
adds to the test's line (criterion 6 of
`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 1 (b) and (c), and
question 6 of its talk): `polish.frozen` leaves out the files the named entry keeps, and a file
added to the named test's line that was no file of the contract at the pass's start, and a plan
whose one change is that file on that line is no change of the contract."""

from lem.model.landing import polish
from unit.landing.broke import (
    MOVED,
    PLAN,
    SEAT_FILES,
    SEAT_LINE,
    SEATS,
    START,
    WORD_FILES,
    entry,
    polishing,
)


def test_a_new_file_on_a_named_test_s_line_and_that_plan_change_are_not_frozen() -> (
    None
):
    tip = START.replace(SEAT_LINE, f"{SEAT_LINE}, `{MOVED}`")
    frozen = polish.frozen(polishing(entry(1, SEATS)), start=START, tip=tip)
    assert not {*SEAT_FILES, MOVED, PLAN} & set(frozen)
    assert WORD_FILES[0] in frozen
