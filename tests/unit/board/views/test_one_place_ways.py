"""The board's line of where the owner answers a question the Inbox holds (the board's part of
criterion 9 of `docs/plans/2026-12-05-one-question-one-place.md`): one place. A talk's wait is
answered in the task's session; every other question in the Inbox, where his words typed in the
session are the one exception. The rule that tells a talk is tested in
`tests/unit/asks/test_place.py`; this file reads the line alone (`ways.asked_way`)."""

from lem.board.inputs.parts import Link
from lem.board.views.panel import ways

LINK = Link(href="http://plannotator.localhost:50026/#thread=m1", label="Inbox")


def test_board_part_of_criterion_9_a_talks_wait_is_answered_in_the_session_alone() -> (
    None
):
    way = ways.asked_way(LINK, talk=True)
    assert (way.said, way.link) == ("Answer in the task’s session on the Mac.", None)
    inbox = ways.asked_way(LINK, talk=False)
    assert (inbox.said, inbox.link, inbox.kind) == (
        "Answer in the Inbox, or type your answer in the task’s session on the Mac.",
        LINK,
        "inbox",
    )
    assert "or in the Inbox" not in inbox.said
