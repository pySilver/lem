"""The personas' read of the criteria that does not run, because each criterion names only the
developer (`stages/interview.md`, step 5; the owner's ruling of 2026-12-02, "No read and no
question").

The interview writes the skip before his yes and asks him nothing: his criteria page, the
criteria's message in his Inbox and the pull request say it in one line. His word that asks for
the read takes the skip back (`no`), and the read runs. A task that Lem 0.4.7 held on the
question whether to skip the read (`skip-read`) gets the interview's wait back from either word.
"""

from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.records.holds import Hold, OwnerHold

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.approvals import Approval
    from lem.records.criteria import Criteria
    from lem.records.task import Task

type Word = Literal["yes", "no"]

INTERVIEW = "the interview waits for the owner"
# Why nobody read the criteria, in the words of his Inbox and of the pull request; his page
# says it in the same words (`stages/interview.md`, step 6), and his word that asks for the read.
NOT_READ = (
    "the personas did not read these criteria, because each names only the developer"
)
READ_THEM = 'Answer "read them" to have them read first.'
# The same line as a sentence: on the board's Criteria tab, and first in his Inbox.
SAID = f"{NOT_READ.capitalize()}."


def told(criteria: Criteria) -> str | None:
    """The line of the criteria's question in his Inbox when their read was skipped, or
    None."""
    if criteria.skip != "yes":
        return None
    return f"{SAID} {READ_THEM}"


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
