"""The place of a question of a task: one rule, read from the task and the machine's word
(`docs/plans/2026-12-05-one-question-one-place.md`, "How it works"; the owner's ruling "A question
of a task has one place, and the moment decides it", 2026-12-05).

In a talk the question waits only in the task's session: a line in its terminal, or one page over
it. A talk is a task that runs with the owner (it goes alone by no cause, `model/owner/alone.py`,
and takes no night's path) while his answer is awaited on its request, its order, its interview or
its criteria. `alone.takes_options` alone cannot tell it: a night's task that still goes alone
takes no options for him, and its questions go to his Inbox; after his "with me" it takes no
night's path, and the same task is a talk. When the task goes alone by his word on it or his
"busy", Lem takes each question's recommended option for him (`alone`). Every other question goes
to the task's thread in his Inbox only: past his yes, a wait of his on a fact, a step or a plan, a
night's task. The owner's Yes or No on a criterion his help on a breaker changed has a rule of its
own (`model/asks/change_ask.py`): a line in the task's session when he typed that help there, else
the task's thread in his Inbox, also while the task goes alone or he is busy, since the change is
his own and Lem takes no pick for him; it is `hold_place_of` with his typed help as the talk. The
place is kept on the ask (`Ask.place`) and on an owner's hold of a request or an
order (`OwnerHold.place`) in the write that records them, and no later word moves it.
"""

from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.owner import alone
from lem.records.holds import HoldPlace, OwnerHold

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.busy import Busy
    from lem.records.holds import OwnerWait
    from lem.records.record import Record
    from lem.records.task import Task

# Where a question of the task goes now: the session, the Inbox, or Lem's pick for the owner.
type Placed = Literal["session", "inbox", "alone"]
# The two places a question waits in, as an ask or an owner's hold keeps them.
IN_SESSION: HoldPlace = "session"
IN_INBOX: HoldPlace = "inbox"
# The waits of a talk: the owner's answer on the request, the order, the interview or the
# criteria (criterion 1).
TALK = frozenset(("request", "order", "interview", "criteria"))


def talk_on(task: Task, on: OwnerWait, busy: Busy | None) -> bool:
    """Whether the task is a talk while the owner's answer is awaited on `on`: the wait is a
    talk's, the task takes no night's path, and it goes alone by no cause."""
    if on not in TALK or alone.night_path(task):
        return False
    return not alone.alone(task, busy).alone


def talk(task: Task, busy: Busy | None) -> bool:
    """Whether the task is a talk now, by the owner's hold on it."""
    hold = task.hold
    return isinstance(hold, OwnerHold) and talk_on(task, hold.on, busy)


def placed(task: Task, busy: Busy | None) -> Placed:
    """Where a question of the task goes now: Lem's pick when it goes alone by the owner's word
    on it or his "busy", the session in a talk, his Inbox otherwise."""
    if alone.takes_options(task, busy):
        return "alone"
    return hold_place_of(talk=talk(task, busy))


def hold_place(task: Task, on: OwnerWait, busy: Busy | None) -> HoldPlace:
    """The place of an owner's hold on `on` that a write puts on `task` now: the session in a
    talk, the Inbox otherwise."""
    return hold_place_of(talk=talk_on(task, on, busy))


def hold_place_of(*, talk: bool) -> HoldPlace:
    """The session for a question of a talk, the Inbox otherwise."""
    return IN_SESSION if talk else IN_INBOX


def hold_placed(before: Task, record: Record, busy: Busy | None) -> Record:
    """The record with the place of the owner's hold that this write put (one the task
    `before` it did not hold), as the task stands in this write, with the owner's word `busy`
    on the machine. A hold the write kept keeps its place, so no later word moves it."""
    hold = record.task.hold
    if not isinstance(hold, OwnerHold) or hold == before.hold:
        return record
    where = hold_place(record.task, hold.on, busy)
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
