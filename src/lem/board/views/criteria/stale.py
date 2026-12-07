"""Whether the personas' read is of the criteria as they stand (`board_model.read_stale` on
`main`, as `land.unread` says it): when it is not, what changed them after it, an approval of the
owner's with other criteria or a change of the build."""

from typing import TYPE_CHECKING

from lem.model.criteria import digest, rewrites
from lem.model.decisions.changes import changes_of

if TYPE_CHECKING:
    from lem.records.approvals import Approval, PersonaRead
    from lem.records.task import Task


def standing(task: Task) -> Approval | None:
    """The approval of the criteria as they stand: the newest, or, after a change of the
    build, an approval of the same texts; None when none has them."""
    found = changes_of(task)
    approvals = task.criteria.approvals
    if found.approved is None or not approvals:
        return None
    if not found.changes:
        return approvals[-1]
    expected = [" ".join(text.split()) for text in found.expected or ()]
    same = [one for one in approvals if digest.flat(one.criteria) == expected]
    return same[-1] if same else None


def read_of(task: Task, read: PersonaRead, approval: Approval | None) -> bool:
    """Whether `read` read the criteria of `approval`: a persona's rewrite taken since is no
    change of them (`model/criteria/rewrites.py`)."""
    if approval is None:
        return read.digest is None
    return rewrites.approval_read(read, task, approval)


def read_stale(task: Task, read: PersonaRead) -> str:
    """What changed the criteria after the read, or "" when it read them as they stand."""
    if not task.criteria.approvals or read_of(task, read, standing(task)):
        return ""
    said = " and".join(causes_of(task, read))
    return f"The criteria changed after this read{said}, and the change was not read."


def causes_of(task: Task, read: PersonaRead) -> list[str]:
    """What changed the criteria after the read: an approval of the owner's with other
    criteria, a change of the build."""
    moment = read.ended or read.started
    later = (one for one in task.criteria.approvals if one.at > moment)
    his = [
        one.number
        for one in later
        if one.by == "owner" and not read_of(task, read, one)
    ]
    history = changes_of(task).history
    causes = [f" by your approval {number}" for number in his[-1:]]
    if any(one.change.at > moment for one in history):
        causes.append(" by a change of the build")
    return causes
