"""Where the board says the owner answers the interview and the criteria: their one place, by
the rule of `model/asks/place.py` (criterion 9 of
`docs/plans/2026-12-05-one-question-one-place.md`): the task's session alone in a talk; else
the task's thread in his Inbox, where his words typed in the session are the one exception. Once
an ask or a hold of the wait is on record, the board says the place its write kept
(`model/asks/place_kept.py`), whatever the owner's word says now."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.board.views import owed
from lem.board.views.criteria import approve
from lem.board.views.panel import held
from lem.board.views.panel.answer import answer
from lem.model.asks import place_kept, waits
from lem.records.asks import Ask, CriteriaWait, Question
from lem.records.busy import Busy
from lem.records.holds import OwnerHold
from lem.records.task import Shape
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.world import Seen
    from lem.records.asks import Place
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


def asked(task: Task, where: Place) -> Ask:
    """The criteria's ask of `task`, bound to the wait that stands, kept by its write in the
    place `where`, with its question open."""
    hold = task.hold
    assert isinstance(hold, OwnerHold)
    bound = CriteriaWait(question=waits.wait_id(task, hold), shown="d")
    return Ask(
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
        criteria=bound,
        place=where,
    )


def kept_in(task: Task, where: Place) -> Task:
    """`task` with its criteria's ask kept in `where`."""
    return replace(task, asks=(asked(task, where),))


def test_busy_said_over_a_criteria_page_of_a_talk_leaves_the_board_saying_the_session() -> (
    None
):
    """Criteria somebody else wrote, asked in a talk as a page over the session; then the
    owner says "busy". The page stays open (`criteria_his`), nothing sends it, and the board
    says the session, where it waits, never the Inbox."""
    task = kept_in(criteria_task(shape=SOMEONE), "session")
    said = answer(task, busy=BUSY)
    assert said.endswith(SESSION_ONLY)
    assert "Inbox" not in said
    assert place_kept.in_session(task, BUSY)


def test_criteria_put_to_the_inbox_under_busy_stay_there_after_back() -> None:
    """Criteria somebody else wrote, asked under "busy" in the Inbox; then the owner says
    "back". The ask waits in the Inbox still, and the board says so."""
    task = kept_in(criteria_task(shape=SOMEONE), "inbox")
    assert answer(task, busy=None).endswith(INBOX_ONLY)
    assert not place_kept.in_session(task, None)


def test_an_interview_ask_kept_in_the_inbox_is_answered_there_whatever_the_word_now() -> (
    None
):
    talk = record("gift-note", status="shaping", hold=INTERVIEW).task
    inbox = replace(
        talk, asks=(replace(asked(criteria_task(), "inbox"), criteria=None),)
    )
    assert answer(inbox, busy=None) == held.INTERVIEW_INBOX
    session = replace(inbox, asks=(replace(inbox.asks[0], place="session"),))
    assert answer(session, busy=BUSY) == held.INTERVIEW


def test_a_request_or_order_hold_keeps_the_place_its_write_put() -> None:
    for on in ("request", "order"):
        kept = OwnerHold(on=on, line="it waits", since=MOMENT, place="session")
        task = record("gift-note", status="shaping", hold=kept).task
        assert place_kept.in_session(task, BUSY)
        inbox = replace(task, hold=replace(kept, place="inbox"))
        assert not place_kept.in_session(inbox, None)


def test_the_criteria_card_says_the_place_their_ask_kept(tmp_path: Path) -> None:
    found = world(tmp_path)
    seen = owed.seen(found, STOCK)
    task = replace(seen.record.task, shape=SOMEONE)
    session = replace(
        with_task(seen, shape=SOMEONE, asks=(asked(task, "session"),)), busy=BUSY
    )
    assert approve.card(found, session).words == approve.IN_SESSION
    inbox = with_task(seen, shape=SOMEONE, asks=(asked(task, "inbox"),))
    assert approve.card(found, inbox).words == approve.IN_INBOX
