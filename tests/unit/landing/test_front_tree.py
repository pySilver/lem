"""A changed tree gives up the front of the merge line (criterion 5 of
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 1): when git's merge of
the approved tip onto the new base differs from the rebased tip, the task that held the front
waits out of the line from the stop line of its run, the next approval holds the front, and once
the review covers the rebased tip, the task comes back before each approval after its own."""

from lem.model.landing import merge_front
from unit.landing.front_line import (
    EXPORT,
    GIFT,
    REBASED,
    REPORT,
    at,
    checked,
    in_round,
    proposed_again,
    rebased,
    stopped,
    waiting,
)
from unit.landing.test_review_stop_front import named


def test_a_changed_tree_gives_up_the_front_and_comes_back_by_its_approval() -> None:
    """`export-notes`, approved at 10:00, is rebased onto `b2` with no conflict into `t2` at
    10:31, whose files differ from git's merge of `t1` onto `b2`: `gift-note`, approved at
    10:05, holds the front. The review of `t2` finds nothing, `t2` is proposed at 10:50, and
    once `gift-note` merged, `export-notes` comes before `report-pdf`, approved at 10:10."""
    gift, report = waiting(GIFT, at(10, 5)), waiting(REPORT, at(10, 10))
    begun = rebased(in_round(waiting(EXPORT, at(10)), at(10, 30)), at(10, 31))
    changed = stopped(begun, merge_front.STOP_TREE, REBASED, at(10, 33))
    assert merge_front.front((changed, gift, report), land="agent") == GIFT
    back = proposed_again(checked(changed, at(10, 45)), at(10, 50), at(10))
    merged = named(gift, GIFT, "landed")
    assert merge_front.front((back, merged, report), land="agent") == EXPORT
