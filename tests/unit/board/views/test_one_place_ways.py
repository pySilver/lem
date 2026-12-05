"""The board's line of where the owner answers a question the Inbox holds (the board's part of
criterion 9 of `docs/plans/2026-12-05-one-question-one-place.md`): one place by the moment. A
talk's wait (his answer on the request, the order, the interview or the criteria, while the task
goes alone by no cause and takes no night's path) is answered in the task's session; every other
question in the Inbox, where his words typed in the session are the one exception."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.board.inputs.parts import Link
from lem.board.views.panel import ways
from lem.board.views.world import Seen
from lem.model.asks import place
from lem.records.busy import Busy
from lem.records.holds import BreakerHold, OwnerHold

if TYPE_CHECKING:
    from lem.records.holds import OwnerWait

SLUG = "gift-note"
LINK = Link(href="http://plannotator.localhost:50026/#thread=m1", label="Inbox")
LATER = MOMENT + timedelta(hours=1)


TALKS: tuple[OwnerWait, ...] = ("request", "order", "interview", "criteria")
OTHERS: tuple[OwnerWait, ...] = ("fact", "step", "plan")


def waits(on: OwnerWait, **task: object) -> Seen:
    """The task, held for the owner's answer on `on`."""
    held = OwnerHold(on=on, line="it waits for the owner", since=MOMENT)
    return Seen(record=record(SLUG, status="shaping", hold=held, **task))


def talking(seen: Seen) -> bool:
    """Whether the task the board sees is a talk now, by the one rule of the place."""
    return place.talk(seen.record.task, seen.busy)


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


def test_board_part_of_criterion_9_the_moment_tells_a_talk() -> None:
    for on in TALKS:
        assert talking(waits(on))
    for on in OTHERS:
        assert not talking(waits(on))
    breaker = Seen(record=record(SLUG, hold=BreakerHold(number=1, since=MOMENT)))
    assert not talking(breaker)
    alone = waits("interview", mode="alone", mode_since=LATER)
    assert not talking(alone)
    busy = Busy(word="busy", at=LATER, machine="studio")
    assert not talking(replace(waits("criteria"), busy=busy))
