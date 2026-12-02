"""The criteria's approval and the wait it ended, in the pull request's checks, with his own
words when a change he worded approved them."""

from typing import TYPE_CHECKING

from lem.model.landing.propose_criteria import HIS

if TYPE_CHECKING:
    from lem.records.approvals import Approval
    from lem.records.base import Moment
    from lem.records.task import Task

STAMP = "%Y-%m-%d %H:%M UTC"
OWNER = "owner"


def ended_by(approvals: tuple[Approval, ...], number: int | None) -> Approval | None:
    """The approval that ended the newest wait, which a later approval does not replace."""
    return next(
        (one for one in approvals if one.number == number and one.by in HIS),
        None,
    )


def worded(approval: Approval) -> str:
    """The owner's own words that his approval rests on, when a change he worded approved
    the criteria; none otherwise."""
    if approval.words is None:
        return ""
    return f', from his own words: "{approval.words}"'


def dated(approval: Approval | None) -> str:
    """The date and actor of an approval that counts as an answer to the owner."""
    if approval is None or approval.by not in HIS:
        return ""
    day = approval.at.date().isoformat()
    if approval.by == OWNER:
        return f"the owner approved them on {day}{worded(approval)}"
    return f"approved on {day} while the task ran without the owner"


def answered(end: Approval) -> str:
    """The approval that ended the wait with its time and actor."""
    when = end.at.strftime(STAMP)
    if end.by == OWNER:
        return f"the owner gave it on {when}{worded(end)}"
    return (
        f"the wait ended without the owner: approved on {when} "
        "while the task ran without the owner"
    )


def waited(since: Moment, end: Approval, newest: Approval) -> str:
    """When the wait began, what ended it and whether the owner approved it again."""
    began, answer = since.strftime(STAMP), answered(end)
    line = f"the criteria waited for the owner's yes from {began}, and {answer}"
    if newest.by != OWNER or newest.number == end.number:
        return line
    again = "again " if end.by == OWNER else ""
    day = newest.at.date().isoformat()
    return f"{line}; the owner approved them {again}on {day}{worded(newest)}"


def of_feature(approval: Approval, feature: str) -> str:
    """The approval a part took from its feature at the split, with the feature named."""
    day = approval.at.date().isoformat()
    whose = f"as part of {feature}'s criteria"
    if approval.by == OWNER:
        return f"the owner approved them {whose} on {day}"
    if approval.by in HIS:
        return f"approved {whose} on {day} while the task ran without the owner"
    return ""


def approved(task: Task, feature: str | None = None) -> str:
    """The wait and its answer when recorded, or the latest approval's date; for a part
    whose approval came from its feature at the split, that approval with the feature
    named."""
    approvals = task.criteria.approvals
    if not approvals:
        return ""
    if feature is not None:
        return of_feature(approvals[-1], feature)
    wait = task.criteria.waited
    newest = approvals[-1]
    if wait is not None:
        end = ended_by(approvals, wait.ended_by)
        if end is not None:
            return waited(wait.since, end, newest)
    return dated(newest)
