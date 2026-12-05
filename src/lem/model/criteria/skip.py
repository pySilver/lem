"""The personas' read of the criteria that does not run, because each criterion names only the
developer (`stages/interview.md`, step 5; the owner's ruling of 2026-12-02, "No read and no
question").

The interview writes the skip before his yes and asks him nothing: his criteria page, the
criteria's message in his Inbox and the pull request say it in one line. A skip is refused once a
lead of the task started, in a task of the night until his first word on it, and in a task of
the day that goes alone now and whose criteria do not wait for his yes (`model/owner/alone.py`).
His "No, read them", a change of the criteria's text, or his "go alone" or "busy" while the
criteria still wait for an approval, takes the skip back, and the read runs. A skip with an
approval of his after it stays as it was when the task goes alone later: the landing counts it
(`model/landing/propose_criteria.py`).
"""

from typing import TYPE_CHECKING, Final, Literal

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.criteria import waits
from lem.model.owner import alone

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.approvals import Approval
    from lem.records.busy import Busy
    from lem.records.criteria import Criteria
    from lem.records.task import Task

type Word = Literal["yes", "no"]

SKIPPED: Final = "yes"

# Why nobody read the criteria, in the words of his Inbox and of the pull request; his page
# says it in the same words (`stages/interview.md`, step 6), and what he answers for the read.
NOT_READ = (
    "the personas did not read these criteria, because each names only the developer"
)
READ_THEM = 'To have them read first, answer "No, read them".'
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
    """Why the read of `task` may not be skipped: a lead of it started, or it takes the night's
    path (a task of the night with no word of his on it since its open); the landing refuses
    such a skip for the same reason."""
    slug = task.slug
    if any(span.name == "lead" for span in task.spans):
        return Refusal(
            "skip-late",
            f"a lead of {slug} started before the skip of the read and the owner's "
            "approval after it: on the standard track from a complete request the read "
            "always runs, as the only approval there (stages/plan.md, step 1)",
            f"the lead runs the read and records it with lem criteria read {slug} done",
        )
    if alone.night_path(task):
        return Refusal(
            "skip-night",
            f"{slug} is a task of the night: the personas' read of its criteria always runs",
            f"run the read and record it with lem criteria read {slug} done ({WITHOUT_HIM})",
        )
    return None


def alone_refused(task: Task, rule: alone.Alone) -> Refusal | None:
    """Why the read of a task off the night's path that goes alone now (the rule `rule`) may
    not be skipped: its criteria take the night's path, read by the personas, unless they wait
    for his yes."""
    if alone.night_path(task) or not rule.alone or rule.criteria_his:
        return None
    slug = task.slug
    return Refusal(
        "skip-alone",
        f"{slug} goes alone: the personas' read of its criteria always runs, as in a task of "
        "the night",
        f"run the read and record it with lem criteria read {slug} done ({WITHOUT_HIM})",
    )


def skipped(task: Task, word: Word, now: datetime, busy: Busy | None) -> Task:
    """The task with the read skipped (`yes`), or with the skip taken back (`no`), with the
    owner's word `busy` on the machine. A skip that stands stays as it is; a new one is refused
    where `refused` and `alone_refused` say."""
    if word == SKIPPED and task.criteria.skip == SKIPPED:
        return task
    refusal = None
    if word == SKIPPED:
        refusal = refused(task) or alone_refused(task, alone.alone(task, busy))
    if refusal is not None:
        raise refusal
    criteria = replace(
        task.criteria,
        skip=word,
        skip_at=now if word == SKIPPED else None,
        skip_approval=None,
    )
    return replace(task, criteria=criteria)


def taken_back(criteria: Criteria) -> Criteria:
    """The criteria with a skip that stands taken back, as a new text of them asks a read
    again; any other word stays."""
    if criteria.skip != SKIPPED:
        return criteria
    return replace(criteria, skip="no", skip_at=None, skip_approval=None)


def gone_alone(task: Task) -> Task:
    """The task with a skip that stands taken back by the owner's "go alone" or "busy", while
    its criteria still wait for an approval (none on record, or a wait of his that stands); as
    it is after an approval, which counts the skip."""
    if task.criteria.approvals and waits.hold_of(task) is None:
        return task
    return replace(task, criteria=taken_back(task.criteria))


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
