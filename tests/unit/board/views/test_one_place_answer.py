"""Where the board says the owner answers the interview and the criteria (criterion 9 of
`docs/plans/2026-12-05-one-question-one-place.md`): their one place, the task's session alone in
a talk; else the task's thread in his Inbox, where his words typed in the session are the one
exception. Once an ask of the wait is on record, the board says the place its write kept,
whatever the owner's word says now.

Each case reads the board's words through a view whose call the release before has too
(`waiting.elsewhere`, `approve.card`), and builds an ask's place as the store decodes it, so
that on that release the file fails on the words that name two places, not on a name it lacks.
The rule of the place itself is tested in `tests/unit/asks/test_place.py` and
`tests/unit/asks/test_place_kept.py`."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.board.views import owed
from lem.board.views.criteria import approve
from lem.board.views.panel import waiting
from lem.board.views.world import Seen
from lem.model.asks import waits
from lem.records.asks import Ask, CriteriaWait, Question
from lem.records.busy import Busy
from lem.records.holds import OwnerHold
from lem.records.task import Shape
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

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
INTERVIEW_IN_SESSION = (
    "The interview runs in the task’s session. Answer its questions there, and "
    "approve the criteria at its end."
)
INTERVIEW_IN_INBOX = (
    "The interview’s questions wait in the task’s thread in your Inbox. Answer them there, "
    "or type your answer in the task’s session."
)
CARD_IN_SESSION = (
    "Approve them, or say what to change, in the task’s session at the Mac."
)
CARD_IN_INBOX = (
    "Approve them, or say what to change, in the task’s thread in your Inbox, or type your "
    "answer in the task’s session at the Mac."
)


def said(task: Task, busy: Busy | None) -> str:
    """Where the board's panel says the owner answers `task`, with his word `busy` on the
    machine."""
    seen = Seen(record=replace(record(task.slug), task=task), busy=busy)
    return waiting.elsewhere(seen, ())


def criteria_task(**fields: object) -> Task:
    """A task whose criteria wait for the owner's yes."""
    return record("gift-note", status="shaping", hold=CRITERIA, **fields).task


def test_a_talks_criteria_are_answered_in_the_session_alone() -> None:
    where = said(criteria_task(), busy=None)
    assert where.endswith(SESSION_ONLY)
    assert "Inbox" not in where


def test_criteria_somebody_else_wrote_under_busy_are_answered_in_the_inbox() -> None:
    assert said(criteria_task(shape=SOMEONE), busy=BUSY).endswith(INBOX_ONLY)


def test_the_interview_of_a_talk_runs_in_the_session_and_of_a_nights_task_in_the_inbox() -> (
    None
):
    talk = record("gift-note", status="shaping", hold=INTERVIEW).task
    assert said(talk, busy=None) == INTERVIEW_IN_SESSION
    night = replace(talk, night=MOMENT.date(), mode="alone")
    assert said(night, busy=None) == INTERVIEW_IN_INBOX


def with_task(seen: Seen, **fields: object) -> Seen:
    """`seen` with its task's `fields` changed."""
    task = replace(seen.record.task, **fields)
    return replace(seen, record=replace(seen.record, task=task))


def test_the_criteria_card_says_the_session_in_a_talk_and_the_inbox_under_busy(
    tmp_path: Path,
) -> None:
    found = world(tmp_path)
    seen = owed.seen(found, STOCK)
    assert approve.card(found, seen).words == CARD_IN_SESSION
    busy = replace(with_task(seen, shape=SOMEONE), busy=BUSY)
    assert approve.card(found, busy).words == CARD_IN_INBOX


def kept(ask: Ask, where: str) -> Ask:
    """`ask` as the store decodes it with the place `where` its write kept."""
    stored = {**msgspec.to_builtins(ask), "place": where}
    return msgspec.json.decode(msgspec.json.encode(stored), type=Ask)


def asked(task: Task, where: str, *, bound: bool = True) -> Ask:
    """The newest ask of `task`, kept in the place `where`, with its question open: bound to
    the criteria's wait that stands, or, with `bound` False, an ask of the interview."""
    hold = task.hold
    assert isinstance(hold, OwnerHold)
    criteria = CriteriaWait(question=waits.wait_id(task, hold), shown="d")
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
        criteria=criteria if bound else None,
    )
    return kept(ask, where)


def kept_in(task: Task, where: str) -> Task:
    """`task` with its criteria's ask kept in `where`."""
    return replace(task, asks=(asked(task, where),))


def test_busy_said_over_a_criteria_page_of_a_talk_leaves_the_board_saying_the_session() -> (
    None
):
    """Criteria somebody else wrote, asked in a talk as a page over the session; then the
    owner says "busy". The page stays open (`criteria_his`), nothing sends it, and the board
    says the session, where it waits, never the Inbox."""
    where = said(kept_in(criteria_task(shape=SOMEONE), "session"), busy=BUSY)
    assert where.endswith(SESSION_ONLY)
    assert "Inbox" not in where


def test_criteria_put_to_the_inbox_under_busy_stay_there_after_back() -> None:
    """Criteria somebody else wrote, asked under "busy" in the Inbox; then the owner says
    "back". The ask waits in the Inbox still, and the board says so."""
    task = kept_in(criteria_task(shape=SOMEONE), "inbox")
    assert said(task, busy=None).endswith(INBOX_ONLY)


def test_an_interview_ask_kept_in_the_inbox_is_answered_there_whatever_the_word_now() -> (
    None
):
    talk = record("gift-note", status="shaping", hold=INTERVIEW).task
    ask = asked(criteria_task(), "inbox", bound=False)
    assert said(replace(talk, asks=(ask,)), busy=None) == INTERVIEW_IN_INBOX
    session = replace(talk, asks=(kept(ask, "session"),))
    assert said(session, busy=BUSY) == INTERVIEW_IN_SESSION


def test_the_criteria_card_says_the_place_their_ask_kept(tmp_path: Path) -> None:
    found = world(tmp_path)
    seen = owed.seen(found, STOCK)
    task = replace(seen.record.task, shape=SOMEONE)
    session = replace(
        with_task(seen, shape=SOMEONE, asks=(asked(task, "session"),)), busy=BUSY
    )
    assert approve.card(found, session).words == CARD_IN_SESSION
    inbox = with_task(seen, shape=SOMEONE, asks=(asked(task, "inbox"),))
    assert approve.card(found, inbox).words == CARD_IN_INBOX
