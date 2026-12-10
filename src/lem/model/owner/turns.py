"""Whose turn a task held for the owner is: his, or Lem's while it settles the wait itself
(`board_model.turn_of` and `goes_on_of` on `main`).

Under the interview's hold he answers its questions until the interview ends; then Lem writes
the criteria, the personas read them and agents grill them against the code, and his yes is
what is missing once the read is in or skipped and each agent of the grilling is closed.
Under the criteria's hold only a read or a grilling that runs is not his. A task that runs
without him, a night's or any other (`model/owner/alone.py`), goes on without him through its
interview and its criteria (`stages/night.md`), and puts no wait of his on its request or one
more fact (`model/task/read_unasked.py`, `model/task/investigation.py`); his order that names no
task Lem has (but in a night's task), a step of his and a plan (a task of the release before)
stay his.
"""

from typing import TYPE_CHECKING

from lem.model.criteria import grilling
from lem.model.owner import alone
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.task import Task

# The owner's waits of the shape: the interview's questions, and the criteria's yes.
INTERVIEW = "interview"
SHAPE = frozenset((INTERVIEW, "criteria"))
# The waits that go on without him in a task that runs without him: the shape's.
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


def his_turn(task: Task) -> bool:
    """Whether the task waits for the owner now: his hold, his turn under it, and a wait that
    does not go on without him."""
    hold = held(task)
    if hold is None or goes_on(task, hold):
        return False
    if hold.on == INTERVIEW:
        return interview_turn(task, hold.since)
    if hold.on == "criteria":
        return not reading(task, hold.since) and not grilling.holds(task)
    return True


def goes_on(task: Task, hold: OwnerHold) -> bool:
    """Whether the wait `hold` goes on without him: a wait of the shape in a night's task, or
    in any other task that runs without him."""
    if hold.on not in GOES_ON:
        return False
    return alone.night_path(task) or alone.alone(task).alone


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
