"""A conflict of the server's rebase, and a red run of its checks on the new base, give up the front
of the merge line (criteria 4 and 3 of
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 1): the task that held
it waits out of the line from the stop line of its run, the next approval holds the front at
once, and the task back from its builder's repair goes before each approval after its own, once
the task in its run at that moment is done."""

import pytest
from msgspec.structs import replace

from lem.model.landing import front_stop, merge_approval, merge_front, proposal_carry
from lem.records.landing.start import Resolution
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
from unit.landing.merges import MOVED, opened
from unit.landing.test_carry import (
    LATER,
    NEXT,
    NOW,
    OWNER,
    RESOLUTION,
    RESOLUTION_READ,
)
from unit.landing.test_review_stop_front import named
from unit.landing.worlds import PROPOSED, REVIEWED, TIP

# The stop line of each criterion's case: the conflict of the rebase (criterion 4), and the red
# run of the checks on the new base (criterion 3).
STOPS = {"a conflict": merge_front.STOP_CONFLICT, "a red run": merge_front.STOP_RED}


@pytest.mark.parametrize("row", STOPS)
def test_a_conflict_or_a_red_run_gives_up_the_front_and_the_repair_comes_back_in_its_turn(
    row: str,
) -> None:
    """The owner approved `export-notes` at 10:00, `gift-note` at 10:05 and `report-pdf` at
    10:10. The rebase of `export-notes` conflicts at 10:31 and is undone, or its checks on the
    new base end red then: `gift-note` holds the front. The repair of `export-notes` is proposed
    at 10:50 while `gift-note` runs on the moved base: `gift-note` keeps the front, and once it
    merged, `export-notes` comes before `report-pdf`."""
    gift, report = waiting(GIFT, at(10, 5)), waiting(REPORT, at(10, 10))
    begun = in_round(waiting(EXPORT, at(10)), at(10, 30))
    conflicted = stopped(begun, STOPS[row], TIP, at(10, 31))
    assert merge_front.front((conflicted, gift, report), land="agent") == GIFT
    fixed = checked(rebased(conflicted, at(10, 45), tip=REPAIRED), at(10, 46))
    back = proposed_again(fixed, at(10, 50), at(10))
    running = in_round(gift, at(10, 40))
    assert merge_front.front((back, running, report), land="agent") == GIFT
    merged = named(gift, GIFT, "landed")
    assert merge_front.front((back, merged, report), land="agent") == EXPORT


def test_his_new_approval_after_a_resolution_ranks_the_task_by_his_first() -> None:
    """Criterion 4, a careful request: the builder's resolution of the conflict of
    `export-notes` ends the owner's approval of 10:00 at the next proposal, and the landing keeps
    that moment; his new approval at 10:20 ranks the task by it, before `report-pdf`, approved at
    10:10. With no resolution in the round, the ended approval keeps no moment."""
    record = waiting(EXPORT, at(10))
    landing = record.landing
    assert landing is not None
    resolved = Resolution(files=("export.py",), before=TIP, after=REPAIRED, base=MOVED)
    ending = replace(landing, resolution=resolved)
    assert merge_approval.first_of(ending, None) == at(10)
    unresolved = replace(landing, resolution=None)
    assert merge_approval.first_of(unresolved, None) is None
    kept = replace(ending, standing=None, first_approval=at(10))
    again = waiting(EXPORT, at(10, 20))
    assert again.landing is not None
    assert merge_approval.first_of(kept, again.landing.standing) == at(10)
    report = waiting(REPORT, at(10, 10))
    ranked = replace(again, landing=replace(again.landing, first_approval=at(10)))
    assert merge_front.front((again, report), land="agent") == REPORT
    assert merge_front.front((ranked, report), land="agent") == EXPORT


def test_a_careful_requests_approval_does_not_carry_over_a_conflict_after_a_clean_rebase() -> (
    None
):
    """Criterion 4, a careful request: the owner approved `export-notes` on `t1`. In one run of
    the front, the server rebased it cleanly into `t2`, then a second move of the base met a
    conflict at `t2`, and the run wrote its stop line. The builder's resolution, read clean by
    the review, ends his approval at the next proposal, so his question goes again; the same
    round of a request that is not careful keeps it. A request the owner made careful during
    the repair ("make it careful"), careful only in the new proposal, ends it too."""
    first_rebase = "9" * 40
    met = replace(RESOLUTION, before=first_rebase)
    judged = []
    for before, now in ((True, True), (False, False), (False, True)):
        record = opened(
            resolution=met,
            reviews=(REVIEWED, RESOLUTION_READ),
            standing=OWNER,
            proposed=replace(PROPOSED, careful=before),
        )
        record = stopped(record, front_stop.CONFLICT, TIP, LATER)
        made, _ = proposal_carry.judged(record, NOW, replace(NEXT, careful=now))
        assert made.owner_merge is not None
        judged.append(made.owner_merge.state)
    assert judged == ["ended", "stands", "ended"]
