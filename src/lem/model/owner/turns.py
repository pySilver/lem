"""Whose turn a task held for the owner is: his, or Lem's while it settles the wait itself
(`board_model.turn_of` and `goes_on_of` on `main`).

Under the interview's hold he answers its questions until the interview ends; then Lem writes
the criteria, the personas read them and agents grill them against the code, and his yes is
what is missing once the read is in or skipped and each agent of the grilling is closed.
Under the criteria's hold only a read or a grilling that runs is not his. A night's task runs
without him: its interview and its criteria go on without him
(`stages/night.md`); an order that names no task, one more fact, a step of his and a plan stay
his. So does a task of the day that goes alone now, by his word on it or his "busy"
(`model/owner/alone.py`), but for the criteria of a request somebody else wrote that wait for his
yes under "busy": their wait stays his once the interview's questions ended, as their ask stays
in his Inbox (decision 7 of `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`). A wait
of the shape of a task that goes alone by "busy" stays his too while a question of his that the
sweep takes is open in the task: the sweep could not take it, and the row stays in "Waits for
you" until a later sweep does (`model/owner/owed.py`;
`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, criterion 2).
"""

from typing import TYPE_CHECKING

from lem.model.criteria import grilling
from lem.model.owner import alone, owed
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.busy import Busy
    from lem.records.task import Task

# The owner's waits of the shape: the interview's questions, and the criteria's yes.
INTERVIEW = "interview"
SHAPE = frozenset((INTERVIEW, "criteria"))
# The waits that go on without him in a night's task, or one that goes alone: the shape's.
GOES_ON = SHAPE


def held(task: Task) -> OwnerHold | None:
    """The owner's hold of the task, or None."""
    hold = task.hold
    return hold if isinstance(hold, OwnerHold) else None


def shaped(task: Task) -> bool:
    """Whether the task is held for the owner's wait in the shape: its interview or its
    criteria."""
    hold = held(task)
    return hold is not None and hold.on in SHAPE


def his_turn(task: Task, busy: Busy | None) -> bool:
    """Whether the task waits for the owner now, with his word `busy` on the machine: his
    hold, his turn under it, and a wait that does not go on without him."""
    hold = held(task)
    if hold is None or goes_on(task, hold, busy):
        return False
    if hold.on == INTERVIEW:
        return interview_turn(task, hold.since)
    if hold.on == "criteria":
        return not reading(task, hold.since) and not grilling.holds(task)
    return True


def goes_on(task: Task, hold: OwnerHold, busy: Busy | None) -> bool:
    """Whether the wait `hold` goes on without him, with his word `busy` on the machine: a wait
    of the shape in a night's task, or in one that goes alone now; under "busy", the wait of
    criteria that are his stays his once the interview's questions ended, and every wait of the
    shape stays his while a question that the sweep takes is open."""
    if hold.on not in GOES_ON:
        return False
    if alone.night_path(task):
        return True
    rule = alone.alone(task, busy)
    if rule.by == "busy" and owed.open_in(task, criteria_his=rule.criteria_his):
        return False
    if not rule.criteria_his:
        return rule.alone
    return hold.on == INTERVIEW and asked(task) is None


def interview_turn(task: Task, since: Moment) -> bool:
    """His turn under the interview's hold: its questions until it ended, then his yes once
    the read is in or skipped and the grilling holds his page no more."""
    ended = asked(task)
    if ended is None:
        return True
    if reading(task, max(since, ended)) or grilling.holds(task):
        return False
    if task.criteria.skip == "yes":
        return True
    ends = (read.ended for read in task.criteria.reads if read.ended is not None)
    return any(end >= ended for end in ends)


def asked(task: Task) -> Moment | None:
    """When the interview's questions ended: the end of its newest span, or None while they
    run or before they began."""
    interviews = [span for span in task.spans if span.name == INTERVIEW]
    return interviews[-1].end if interviews else None


def reading(task: Task, since: Moment) -> bool:
    """Whether the personas' read of the criteria runs now: begun since `since`, not ended."""
    return any(
        read.ended is None and read.started >= since for read in task.criteria.reads
    )
