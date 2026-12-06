"""Where the question of the owner's wait stands, by the place its write kept
(`model/asks/place_kept.py`; `docs/plans/2026-12-05-one-question-one-place.md`): on the hold for
a request or an order, on the ask that carries the wait for the interview or the criteria, and
by the rule of the moment while no such ask waits. A word of his said after the write moves
nothing. The board's words over this rule are tested in
`tests/unit/board/views/test_one_place_answer.py`."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.model.asks import place_kept, waits
from lem.records.asks import Ask, CriteriaWait, Question
from lem.records.busy import Busy
from lem.records.holds import OwnerHold
from lem.records.task import Shape

if TYPE_CHECKING:
    from lem.records.asks import Place
    from lem.records.task import Task

BUSY = Busy(word="busy", at=datetime(2026, 12, 5, 8, 0, tzinfo=UTC), machine="macbook")
SOMEONE = Shape(type="feat", why="a ticket", track="full", someone_else=True)
CRITERIA = OwnerHold(
    on="criteria", line="the criteria wait for the owner", since=MOMENT
)


def kept_in(where: Place) -> Task:
    """Criteria somebody else wrote, with their ask bound to the wait that stands and kept by
    its write in `where`, its question open."""
    task = record("gift-note", status="shaping", hold=CRITERIA, shape=SOMEONE).task
    ask = Ask(
        id="q1-20261205T080000Z",
        kind="page",
        path="ask/q1-20261205T080000Z/question.md",
        digest="d",
        title="The criteria",
        thread=task.slug,
        idempotency_key=f"lem-{task.slug}-q1-20261205T080000Z",
        asked=MOMENT,
        questions=(
            Question(number=1, block="question", prompt="Approve the criteria?"),
        ),
        criteria=CriteriaWait(question=waits.wait_id(task, CRITERIA), shown="d"),
        place=where,
    )
    return replace(task, asks=(ask,))


def test_criteria_asked_in_a_talk_stay_in_the_session_after_busy() -> None:
    assert place_kept.in_session(kept_in("session"), BUSY)


def test_criteria_put_to_the_inbox_under_busy_stay_there_after_back() -> None:
    assert not place_kept.in_session(kept_in("inbox"), None)


def test_a_request_or_order_hold_keeps_the_place_its_write_put() -> None:
    for on in ("request", "order"):
        kept = OwnerHold(on=on, line="it waits", since=MOMENT, place="session")
        task = record("gift-note", status="shaping", hold=kept).task
        assert place_kept.in_session(task, BUSY)
        inbox = replace(task, hold=replace(kept, place="inbox"))
        assert not place_kept.in_session(inbox, None)
