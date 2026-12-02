"""The personas' read of the criteria that does not run, because each criterion names only the
developer (`stages/interview.md`, step 5; the owner's ruling of 2026-12-02, "No read and no
question").

The interview writes the skip before his yes and asks him nothing: his criteria page, the
criteria's message in his Inbox and the pull request say it in one line. A skip is refused once a
lead of the task started, and in a task of the night. His No with the note "read them", or a
change of the criteria's text, takes the skip back, and the read runs. A task that Lem 0.4.8 held
on the question whether to skip the read (`skip-read`) gets the interview's wait back from
either word.
"""

from typing import TYPE_CHECKING, Final, Literal

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.records.holds import Hold, OwnerHold

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.approvals import Approval
    from lem.records.criteria import Criteria
    from lem.records.task import Task

type Word = Literal["yes", "no"]

SKIPPED: Final = "yes"

INTERVIEW = "the interview waits for the owner"
# Why nobody read the criteria, in the words of his Inbox and of the pull request; his page
# says it in the same words (`stages/interview.md`, step 6), and what he answers for the read.
NOT_READ = (
    "the personas did not read these criteria, because each names only the developer"
)
READ_THEM = 'To have them read first, answer No with the note "read them".'
# The same line as a sentence: on the board's Criteria tab, and first in his Inbox.
SAID = f"{NOT_READ.capitalize()}."
WITHOUT_HIM = 'stages/interview.md, "Without him"'


def told(criteria: Criteria) -> str | None:
    """The line of the criteria's question in his Inbox when their read was skipped, or
    None."""
    if criteria.skip != SKIPPED:
        return None
    return f"{SAID} {READ_THEM}"


def refused(task: Task) -> Refusal | None:
    """Why the read of `task` may not be skipped: a lead of it started, or it is a task of the
    night; the landing refuses such a skip for the same reason."""
    slug = task.slug
    if any(span.name == "lead" for span in task.spans):
        return Refusal(
            "skip-late",
            f"a lead of {slug} started before the skip of the read and the owner's "
            "approval after it: on the standard track from a complete request the read "
            "always runs, as the only approval there (stages/plan.md, step 1)",
            f"the lead runs the read and records it with lem criteria read {slug} done",
        )
    if task.night is not None:
        return Refusal(
            "skip-night",
            f"{slug} is a task of the night: the personas' read of its criteria always runs",
            f"run the read and record it with lem criteria read {slug} done ({WITHOUT_HIM})",
        )
    return None


def held(task: Task) -> Hold | None:
    """The hold after a word on the skip: the interview's in place of the question that Lem
    0.4.8 asked, from the moment it began; any other hold stays."""
    hold = task.hold
    if isinstance(hold, OwnerHold) and hold.on == "skip-read":
        return OwnerHold(on="interview", line=INTERVIEW, since=hold.since)
    return hold


def skipped(task: Task, word: Word, now: datetime) -> Task:
    """The task with the read skipped (`yes`), or with the skip taken back (`no`). A skip that
    stands stays as it is; a new one is refused where `refused` says."""
    if word == SKIPPED and task.criteria.skip == SKIPPED:
        return task
    refusal = refused(task) if word == SKIPPED else None
    if refusal is not None:
        raise refusal
    criteria = replace(
        task.criteria,
        skip=word,
        skip_at=now if word == SKIPPED else None,
        skip_approval=None,
    )
    return replace(task, criteria=criteria, hold=held(task))


def taken_back(criteria: Criteria) -> Criteria:
    """The criteria with a skip that stands taken back, as a new text of them asks a read
    again; any other word stays."""
    if criteria.skip != SKIPPED:
        return criteria
    return replace(criteria, skip="no", skip_at=None, skip_approval=None)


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
