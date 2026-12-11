"""The weekly digest's line on the tasks that waited on a question of the owner's after his own
yes to their criteria (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 10
and task 6; decisions 5, 10 and 13 of the task): how many, the length of each wait, the task with
the longest, and how many waited past 30 minutes, the wait of the parked pick by time.

A wait is one ask of a task (`Task.asks`), one message in his Inbox with its questions, whose
receipt found it after his yes, no criteria's ask and no talk's page (`Ask.after_yes`,
`model/asks/after_yes.py`).
The server's own messages (a breaker, a plan to read, a merge call) are no ask, so no wait. It
runs from the moment the message reached his Inbox (`Receipt.at`) to the end of its last
question: his answer as the Inbox dates the reply that sent it (`Answer.sent_at`), Lem's moment
for an answer with no Inbox reply (a page at the Mac, words typed in the session), or its
withdrawal (`Question.withdrawn`). Several questions of one message answered in one reply are one
wait of the task, not one for each question.

A wait counts in the digest whose window holds the moment Lem learned its end (`Answer.at`, or
`withdrawn`), by the rule that puts each merge in one digest (`week.inside`): no wait is counted
twice, none is lost between two windows, and a wait still open at a digest counts in the one after
it ends. A reply he sent before Monday 08:00 that Lem took after that digest counts in the next
one, with its length from the Inbox's times (decision 5 of the task).
"""

from datetime import datetime, timedelta
from operator import attrgetter
from typing import TYPE_CHECKING

from lem.addons.inbox import week
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.asks import Ask, Question
    from lem.records.record import Record

# The wait of the parked pick by time (the owner's `[auto_pick]` of Lem 0.4.19, `minutes = 30`).
PAST_MINUTES = 30
PAST = timedelta(minutes=PAST_MINUTES)
NONE = "No task waited on a question of yours after your yes."
MINUTE = 60


class Wait(Frozen, frozen=True, kw_only=True):
    """One wait that ended: its task, its length, and when Lem learned its end."""

    task: str
    length: timedelta
    learned: datetime


type Waits = tuple[Wait, ...]


def ended_of(question: Question) -> tuple[datetime, datetime] | None:
    """When Lem learned the end of the question's wait, and when it ended by the Inbox's times;
    None while it waits, or for a withdrawal with no moment on record."""
    answer = question.answer
    if answer is not None:
        return answer.at, answer.sent_at or answer.at
    if question.withdrawn is not None:
        return question.withdrawn, question.withdrawn
    return None


def wait_of(slug: str, ask: Ask) -> Wait | None:
    """The wait of the ask `ask` of the task `slug`, once each of its questions ended; None for
    an ask that is no wait past his yes, or while a question of it waits."""
    if not ask.after_yes or ask.receipt is None or not ask.questions:
        return None
    ends = [ended_of(one) for one in ask.questions]
    if None in ends:
        return None
    learned = max(one[0] for one in ends if one)
    ended = max(one[1] for one in ends if one)
    length = max(ended - ask.receipt.at, timedelta(0))
    return Wait(task=slug, length=length, learned=learned)


def waits_in(records: tuple[Record, ...], window: week.Window) -> Waits:
    """The waits of `records` whose end Lem learned in `window`, shortest first."""
    found = (
        wait_of(record.task.slug, ask) for record in records for ask in record.task.asks
    )
    inside = (one for one in found if one and week.inside(one.learned, window))
    return tuple(sorted(inside, key=attrgetter("length", "learned")))


def said_of(length: timedelta) -> str:
    """A wait's length as the line says it: `12 min`, `6 h`, `1 h 5 min`, whole minutes."""
    minutes = int(length.total_seconds()) // MINUTE
    hours, rest = divmod(minutes, MINUTE)
    if not minutes:
        return "under 1 min"
    if not hours:
        return f"{rest} min"
    return f"{hours} h {rest} min" if rest else f"{hours} h"


def line_of(waits: Waits) -> str:
    """The digest's line on `waits`, shortest first, in the words of criterion 10's case."""
    if not waits:
        return NONE
    count = len({one.task for one in waits})
    tasks = "1 task" if count == 1 else f"{count} tasks"
    lengths = ", ".join(said_of(one.length) for one in waits)
    past = sum(one.length > PAST for one in waits) or "none"
    longest = waits[-1].task
    return (
        f"{tasks} waited on a question of yours after your yes: {lengths}; the longest in "
        f"{longest}; {past} past {PAST_MINUTES} minutes."
    )
