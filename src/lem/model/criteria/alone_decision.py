"""What an approval of the criteria without the owner writes beside the approval: the owner's
merge mark in a task that goes alone (decision 4 of
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`), and the decision of Lem's over
criteria whose ask his "go alone" or "busy" withdrew
(`docs/plans/2026-12-05-one-question-one-place.md`, criterion 6 and task 2; question 7 of its
plan talk).

The criteria's ask has no recommended option (`model/asks/criteria_text.py`), so the word takes
no pick for it (`model/asks/alone_picks.py`): its "recommended option" is the approval without
him, `lem criteria approve --alone` after the personas' read. That approval logs, in its own
write, one decision for each such ask of the wait it ends: "the criteria as written, approved
without the owner", with the why "the task goes alone: ask ID", which the pull request lists with
the other picks of the task's going alone (`model/task/went_alone.py`, `picked`).
"""

from typing import TYPE_CHECKING

from lem.model.asks import alone_picks, waits
from lem.model.criteria import waits as criteria_waits
from lem.model.decisions import log
from lem.model.task import merge_mark
from lem.records.decisions import Taken

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.asks import Ask
    from lem.records.busy import Busy
    from lem.records.record import Record
    from lem.records.task import Task

WHAT = "the owner's yes to the criteria"
CHOSE = "the criteria as written, approved without the owner"


def why_of(ask: Ask) -> str:
    """The why of the decision over `ask`, which names it."""
    return f"{alone_picks.WHY}: ask {ask.id}"


def withdrawn_alone(ask: Ask, wait: str) -> bool:
    """Whether `ask` is bound to the criteria's wait `wait` and the task's going alone withdrew
    its question."""
    if ask.criteria is None or ask.criteria.question != wait:
        return False
    return any(one.went_alone for one in ask.questions)


def went_alone(task: Task) -> tuple[Ask, ...]:
    """Each criteria's ask of the wait that stands whose question the task's going alone
    withdrew, and whose decision is not on record yet."""
    hold = criteria_waits.hold_of(task)
    if hold is None:
        return ()
    wait = waits.wait_id(task, hold)
    whys = {one.why for one in task.decisions if isinstance(one, Taken)}
    return tuple(
        ask
        for ask in task.asks
        if withdrawn_alone(ask, wait) and why_of(ask) not in whys
    )


def decided(record: Record, now: datetime) -> Record:
    """The record with the decision of Lem's over each criteria's ask that the task's going
    alone withdrew, for the approval without him that ends their wait."""
    for ask in went_alone(record.task):
        why = why_of(ask)
        said = log.Logged(what=WHAT, chose=CHOSE, why=why, by="lem")
        record = log.logged(record, asked=said, now=now)
    return record


def marked(record: Record, busy: Busy | None, now: datetime) -> Record:
    """The record after an approval without the owner, with his merge mark when the task goes
    alone now by his word on it or his "busy" `busy` and has none."""
    return merge_mark.acted(record, busy, now)
