"""The merge agent's "merge" holds the front of the merge line (criterion 2 of
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 1): a request the merge
agent cleared waits in the line by the moment of its read, as an approved one waits by the moment
of the owner's approval, and at the front it goes onto the moved base with no second read, still
with no approval of the owner's."""

from lem.model.landing import merge_approval, merge_front, phases
from unit.landing.front_line import EXPORT, GIFT, REPORT, at, cleared, waiting
from unit.landing.merges import moved
from unit.landing.test_review_stop_front import named


def test_a_clearance_takes_its_turn_and_its_run_on_the_moved_base() -> None:
    """`gift-note`, cleared by the merge agent at 11:00, is first in the line once
    `export-notes` merged, before `report-pdf`, which the owner approved at 11:30; on the base
    `export-notes` merged onto, its next step is the run on that base, not a new read."""
    gift = cleared(GIFT, at(11))
    found = phases.due(gift, moved(front=GIFT))
    assert found.step == "start", found
    assert merge_approval.stands(gift).standing is None
    merged = named(waiting(EXPORT, at(10)), EXPORT, "landed")
    line = (merged, gift, waiting(REPORT, at(11, 30)))
    assert merge_front.front(line, land="agent") == GIFT
