"""Where the board says the owner answers the interview and the criteria: their one place, by
the rule of `model/asks/place.py` (criterion 9 of
`docs/plans/2026-12-05-one-question-one-place.md`): the task's session alone in a talk; else
the task's thread in his Inbox, where his words typed in the session are the one exception."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.board.views import owed
from lem.board.views.criteria import approve
from lem.board.views.panel import held
from lem.board.views.panel.answer import answer
from lem.records.busy import Busy
from lem.records.holds import OwnerHold
from lem.records.task import Shape
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.world import Seen
    from lem.records.task import Task

STOCK = "stock-on-product-page"
BUSY = Busy(word="busy", at=datetime(2026, 12, 5, 8, 0, tzinfo=UTC), machine="macbook")
SOMEONE = Shape(type="feat", why="a ticket", track="full", someone_else=True)
CRITERIA = OwnerHold(
    on="criteria", line="the criteria wait for the owner", since=MOMENT
)
INTERVIEW = OwnerHold(on="interview", line="the interview waits", since=MOMENT)
SESSION_ONLY = "Approve or change them in the task’s session."
INBOX_ONLY = (
    "Approve or change them in its thread in your Inbox, or type your answer in the "
    "task’s session."
)


def criteria_task(**fields: object) -> Task:
    """A task whose criteria wait for the owner's yes."""
    return record("gift-note", status="shaping", hold=CRITERIA, **fields).task


def test_a_talks_criteria_are_answered_in_the_session_alone() -> None:
    said = answer(criteria_task(), busy=None)
    assert said.endswith(SESSION_ONLY)
    assert "Inbox" not in said


def test_criteria_somebody_else_wrote_under_busy_are_answered_in_the_inbox() -> None:
    said = answer(criteria_task(shape=SOMEONE), busy=BUSY)
    assert said.endswith(INBOX_ONLY)


def test_the_interview_of_a_talk_runs_in_the_session_and_of_a_nights_task_in_the_inbox() -> (
    None
):
    talk = record("gift-note", status="shaping", hold=INTERVIEW).task
    assert answer(talk, busy=None) == held.INTERVIEW
    night = replace(talk, night=MOMENT.date(), mode="alone")
    assert answer(night, busy=None) == held.INTERVIEW_INBOX


def with_task(seen: Seen, **fields: object) -> Seen:
    """`seen` with its task's `fields` changed."""
    task = replace(seen.record.task, **fields)
    return replace(seen, record=replace(seen.record, task=task))


def test_the_criteria_card_says_the_session_in_a_talk_and_the_inbox_under_busy(
    tmp_path: Path,
) -> None:
    found = world(tmp_path)
    seen = owed.seen(found, STOCK)
    talk = approve.card(found, seen)
    assert talk.words == approve.IN_SESSION
    assert "Inbox" not in approve.IN_SESSION
    busy = replace(with_task(seen, shape=SOMEONE), busy=BUSY)
    inbox = approve.card(found, busy)
    assert inbox.words == approve.IN_INBOX
