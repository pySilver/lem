"""A conflict of the server's rebase gives up the front of the merge line (criterion 4 of
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 1): the task that held
it waits out of the line from the stop line of its run, the next approval holds the front at
once, and the task back from its builder's repair goes before each approval after its own, once
the task in its run at that moment is done."""

from lem.model.landing import merge_front
from unit.landing.front_line import (
    EXPORT,
    GIFT,
    REPAIRED,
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
from unit.landing.worlds import TIP


def test_a_conflict_gives_up_the_front_and_the_repair_comes_back_by_its_approval() -> (
    None
):
    """The owner approved `export-notes` at 10:00, `gift-note` at 10:05 and `report-pdf` at
    10:10. The rebase of `export-notes` conflicts at 10:31 and is undone: `gift-note` holds the
    front. The repair of `export-notes` is proposed at 10:50 while `gift-note` runs on the
    moved base: `gift-note` keeps the front, and once it merged, `export-notes` comes before
    `report-pdf`."""
    gift, report = waiting(GIFT, at(10, 5)), waiting(REPORT, at(10, 10))
    begun = in_round(waiting(EXPORT, at(10)), at(10, 30))
    conflicted = stopped(begun, merge_front.STOP_CONFLICT, TIP, at(10, 31))
    assert merge_front.front((conflicted, gift, report), land="agent") == GIFT
    fixed = checked(rebased(conflicted, at(10, 45), tip=REPAIRED), at(10, 46))
    back = proposed_again(fixed, at(10, 50), at(10))
    running = in_round(gift, at(10, 40))
    assert merge_front.front((back, running, report), land="agent") == GIFT
    merged = named(gift, GIFT, "landed")
    assert merge_front.front((back, merged, report), land="agent") == EXPORT
