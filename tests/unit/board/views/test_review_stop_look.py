"""The look of the review's stop on the board's sidebar
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`; the merge review's must-fix of tip
323e8e18a): the stop is a question that waits for the owner, so it is no red "Blocked:" notice
and no flag of a stopped task on the folded rail, and its row in what waits for him takes the
look of his question; any other block of a stopped session keeps the notice and the look of a
fault."""

from lem.board.views.frame import counted, notices, sidebar
from lem.board.views.waits import kinds
from unit.board.views.small import world
from unit.board.views.test_review_stop_words import SLUG, blocked, row_of, stopped


def test_the_reviews_stop_is_no_notice_and_no_flag_of_a_stopped_task() -> None:
    seen = world(stopped())
    found = notices.notices(seen, counted.counted(seen))
    assert found == ()
    assert sidebar.flags(found) == ()
    other = world(blocked())
    (notice,) = notices.notices(other, counted.counted(other))
    assert (notice.id, notice.look, notice.icon, notice.head) == (
        f"notice-blocked-{SLUG}",
        "bad",
        "triangle-exclamation",
        "Blocked:",
    )


def test_the_stops_row_waits_for_the_owner_in_the_look_of_his_question() -> None:
    seen = stopped()
    counts = counted.counted(world(seen))
    assert counts.waits == 1
    assert kinds.said(seen, row_of(seen)) == kinds.Said(
        "you", "user", "since the review stopped it"
    )
    other = blocked()
    assert kinds.said(other, row_of(other)) == kinds.Said(
        "bad", "triangle-exclamation", "since it stopped"
    )
