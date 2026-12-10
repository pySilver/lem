"""The place of a question of a task: one rule, read from the task
(`docs/plans/2026-12-05-one-question-one-place.md`, "How it works"; the owner's ruling "A question
of a task has one place, and the moment decides it", 2026-12-05).

In a talk the question waits only in the task's session: a line in its terminal, or one page over
it. A talk is a task that runs with the owner (it goes alone by no cause, `model/owner/alone.py`,
and takes no night's path) while his answer is awaited on its request, its order, its interview or
its criteria. Every other question goes to the task's thread in his Inbox only: past his yes, a
wait of his on a fact, a step or a plan, and his order that names no task Lem has in a task that
runs without him (`model/task/read_unasked.py`). Else a task that runs without him, a night's too,
asks him nothing, and its question takes no place: `placed` refuses it (`alone.unasked`). The
owner's Yes or No on a criterion his help on a breaker changed has a rule of
its own (`model/asks/change_ask.py`): the task's session when he typed that help there, else the
task's thread in his Inbox, also while the task runs without him, since the change is his own; it
is `hold_place_of` with his typed help as the talk. The place is kept on the ask (`Ask.place`) and
on an owner's hold of a request or an order (`OwnerHold.place`) in the write that records them,
and no later word moves it. While the owner is away from the Mac, a move carries the open
questions of a talk to his Inbox in one new ask placed there (`moved.py`), and the place kept on
each ask and hold stays as it was; while that ask waits there, the talk puts no new question
(`moved_line.py`).
"""

from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.asks import moved_line
from lem.model.owner import alone
from lem.records.holds import HoldPlace, OwnerHold

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.holds import OwnerWait
    from lem.records.record import Record
    from lem.records.task import Task

# Where a question of the task goes now: the session or the Inbox.
type Placed = Literal["session", "inbox"]
# The two places a question waits in, as an ask or an owner's hold keeps them.
IN_SESSION: HoldPlace = "session"
IN_INBOX: HoldPlace = "inbox"
# The waits of a talk: the owner's answer on the request, the order, the interview or the
# criteria (criterion 1).
TALK = frozenset(("request", "order", "interview", "criteria"))


def talk_on(task: Task, on: OwnerWait) -> bool:
    """Whether the task is a talk while the owner's answer is awaited on `on`: the wait is a
    talk's, the task takes no night's path, and it goes alone by no cause."""
    if on not in TALK or alone.night_path(task):
        return False
    return not alone.alone(task).alone


def talk(task: Task) -> bool:
    """Whether the task is a talk now, by the owner's hold on it."""
    hold = task.hold
    return isinstance(hold, OwnerHold) and talk_on(task, hold.on)


def placed(task: Task) -> Placed:
    """Where a question of the task goes now: the session in a talk, his Inbox otherwise;
    refused in a task that runs without the owner, a night's too, which asks him nothing
    (`alone.unasked`), and in a talk whose questions a move took to his Inbox while they wait
    there (`moved_line.asked_anew`)."""
    refusal = alone.unasked(task)
    if refusal is not None:
        raise refusal
    in_talk = talk(task)
    moved_away = moved_line.asked_anew(task) if in_talk else None
    if moved_away is not None:
        raise moved_away
    return hold_place_of(talk=in_talk)


def hold_place(task: Task, on: OwnerWait) -> HoldPlace:
    """The place of an owner's hold on `on` that a write puts on `task` now: the session in a
    talk, the Inbox otherwise."""
    return hold_place_of(talk=talk_on(task, on))


def hold_place_of(*, talk: bool) -> HoldPlace:
    """The session for a question of a talk, the Inbox otherwise."""
    return IN_SESSION if talk else IN_INBOX


def hold_placed(before: Task, record: Record) -> Record:
    """The record with the place of the owner's hold that this write put (one the task
    `before` it did not hold), as the task stands in this write. A hold the write kept keeps its
    place, so no later word moves it."""
    hold = record.task.hold
    if not isinstance(hold, OwnerHold) or hold == before.hold:
        return record
    where = hold_place(record.task, hold.on)
    task = replace(record.task, hold=replace(hold, place=where))
    return replace(record, task=task)


def sendable(ask: Ask, slug: str) -> None:
    """Refuse the send of an ask of a talk, which waits in the task's session alone."""
    if ask.place == IN_INBOX:
        return
    raise Refusal(
        "ask-in-session",
        f"the ask {ask.id} of {slug} waits in the task's session, and a question of a talk "
        "goes to no Inbox",
        f"say its question in the session, or open its page: lem ask page {slug} {ask.id}",
    )
