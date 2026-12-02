"""The skip of the personas' read of the criteria (`stages/interview.md`, step 5).

`yes` skips the read, `no` takes the skip back, and the read runs. A task that Lem 0.4.7 held on
the question whether to skip the read (`skip-read`) gets the interview's wait back from either
word.
"""

from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.records.holds import Hold, OwnerHold

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.approvals import Approval
    from lem.records.task import Task

type Word = Literal["yes", "no"]

INTERVIEW = "the interview waits for the owner"


def held(task: Task) -> Hold | None:
    """The hold after a word on the skip: the interview's in place of the question that Lem
    0.4.7 asked, from the moment it began; any other hold stays."""
    hold = task.hold
    if isinstance(hold, OwnerHold) and hold.on == "skip-read":
        return OwnerHold(on="interview", line=INTERVIEW, since=hold.since)
    return hold


def skipped(task: Task, word: Word, now: datetime) -> Task:
    """The task with the read skipped (`yes`), or with the skip taken back (`no`)."""
    criteria = replace(
        task.criteria,
        skip=word,
        skip_at=now if word == "yes" else None,
        skip_approval=None,
    )
    return replace(task, criteria=criteria, hold=held(task))


def approval_of(task: Task, approval: Approval) -> int | None:
    """The first owner approval written after the skip and before any lead starts."""
    criteria = task.criteria
    if criteria.skip_approval is not None:
        return criteria.skip_approval
    if criteria.skip_at is None or approval.by != "owner":
        return None
    if any(span.name == "lead" for span in task.spans):
        return None
    return approval.number
