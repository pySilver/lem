"""An approval of a task's criteria: the checks of who approves, and the record after it
(`criteria.cmd_approve` on `main`).

Each approval is a new one, with a number of its own, also of a text approved before; it keeps
the criteria word for word, each with its case and chart and with no test line, their mark, and
the approval it replaces. The owner's yes, and an approval without him, end the wait of the
criteria for his yes; after an interview, they need the criteria's load part (`load_part.py`).
Only his own yes is written as his answer to the wait: an approval without him ends the wait by
its number, and an answer of his on the wait's question (a No) stays as he gave it. Who may
approve without him reads whether the task goes alone now, by its word or his "busy"
(`model/owner/alone.py`). An approval without him over criteria whose ask his "go alone" or
"busy" withdrew logs a decision of Lem's in the same write (`alone_decision.py`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.criteria import (
    alone_decision,
    approvers,
    digest,
    grilling,
    load_part,
    skip,
    waits,
    yes,
)
from lem.model.criteria.read import Sheet
from lem.records import approvals, base
from lem.records.journal.task import CriteriaNoted

if TYPE_CHECKING:
    from lem.records.busy import Busy
    from lem.records.criteria import Criteria
    from lem.records.criterion import Criterion
    from lem.records.record import Record
    from lem.records.task import Task

# Who ends the wait for the owner's yes: his yes, and an approval without him.
OWNER = "owner"
ALONE = "alone"
ENDS_WAIT = frozenset((OWNER, ALONE))


class Asked(base.Frozen, frozen=True, kw_only=True):
    """An approval asked for: by whom, of which criteria, why its request is not his own
    sentence (None when it is), whether the criteria may carry the lead's test lines (the
    plan's own), and for his yes the mark of the bytes it approves."""

    by: approvals.ApprovedBy
    sheet: Sheet
    other: str | None = None
    plan: bool = False
    shown: str | None = None


def untested(asked: Asked) -> Refusal | None:
    """The criteria the owner approves have no test line: the lead adds them in the plan."""
    tested = [one.number for one in asked.sheet.criteria if one.tests or one.no_test]
    if not tested or asked.plan:
        return None
    return Refusal(
        "test-lines",
        f"criterion {tested[0]} has a test line, and the criteria the owner approves have "
        "none",
        "take the test lines out: the lead adds them in the plan",
    )


def refusal_of(task: Task, asked: Asked, busy: Busy | None) -> Refusal | None:
    """Why the approval `asked` may not be made now, with the owner's word `busy` on the
    machine ("busy" or "back", None with none), or None."""
    by, sheet = asked.by, asked.sheet
    said = approvers.no_on_record(task, by) or untested(asked)
    if said or by == OWNER:
        return said
    if by == "lem":
        return approvers.by_lem(task, sheet, asked.other, busy)
    if by == ALONE:
        return approvers.by_alone(task, sheet, asked.other, busy)
    return approvers.by_read(task, sheet)


def untested_criterion(criterion: Criterion) -> Criterion:
    """A criterion as an approval keeps it: with its case and chart, and no test line."""
    return replace(criterion, tests=(), no_test=None)


def approval_of(task: Task, asked: Asked, now: base.Moment) -> approvals.Approval:
    """The approval `asked`, numbered after the task's last one."""
    sheet = asked.sheet
    kept = tuple(untested_criterion(one) for one in sheet.criteria)
    before = task.criteria.approvals
    return approvals.Approval(
        number=len(before) + 1,
        at=now,
        by=asked.by,
        size=sheet.size,
        why=sheet.why,
        digest=digest.of_texts(sheet.size, kept),
        criteria=kept,
        how=sheet.how,
        replaces=before[-1].number if before else None,
        load=sheet.load.text or None,
    )


def recorded(task: Task, sheet: Sheet, approval: approvals.Approval) -> Criteria:
    """What the task knows of its criteria after `approval` of the criteria `sheet`: the first
    approval of the owner, or one without him, after their newest wait ends it."""
    criteria = task.criteria
    wait = criteria.waited
    if wait is not None and wait.ended_by is None and approval.by in ENDS_WAIT:
        wait = replace(wait, ended_by=approval.number)
    return replace(
        criteria,
        waited=wait,
        size=sheet.size,
        why=sheet.why,
        criteria=sheet.criteria,
        how=sheet.how,
        digest=sheet.digest,
        approvals=(*criteria.approvals, approval),
        skip_approval=skip.approval_of(task, approval),
    )


def approved(
    record: Record, *, asked: Asked, now: base.Moment, busy: Busy | None
) -> Record:
    """The approval, and his yes when it is his, in one record, after the rules of who
    approves, with the owner's word `busy` on the machine; refused while an agent of the
    grilling is still open, so that no yes comes before what it found. An approval without him
    in a task that goes alone writes his merge mark in the same write when it has none."""
    task = record.task
    if grilling.holds(task):
        raise Refusal(
            "grilling-open",
            f"an agent still grills {task.slug}'s criteria against the code, and his page "
            "waits for what it finds",
            f"lem criteria grill {task.slug} done --seat N closes each open agent, with its "
            'answer file (--file ANSWER) or why it gave none (--why "WHY"); lem criteria '
            f"grilled {task.slug} names the open ones (stages/interview.md, step 5)",
        )
    refusal = refusal_of(task, asked, busy)
    if refusal is None and asked.by in ENDS_WAIT:
        refusal = load_part.missing(record, asked.sheet)
    if refusal is not None:
        raise refusal
    if asked.by == OWNER:
        task = yes.answered_yes(task, asked.shown, now)
    elif asked.by == ALONE:
        record = alone_decision.decided(record, now)
        task = record.task
    approval = approval_of(task, asked, now)
    noted = CriteriaNoted(
        at=now,
        event="approved",
        by=approval.by,
        number=approval.number,
        size=approval.size,
    )
    task = replace(
        task,
        criteria=recorded(task, asked.sheet, approval),
        hold=waits.hold_after(task, ends=asked.by in ENDS_WAIT),
    )
    record = replace(record, task=task, journal=(*record.journal, noted))
    if asked.by != ALONE:
        return record
    return alone_decision.marked(record, busy, now)
