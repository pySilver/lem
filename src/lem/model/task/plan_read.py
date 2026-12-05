"""The owner's read of a committed plan (`docs/plans/2026-12-05-one-question-one-place.md`,
criterion 4): a task that stops after its plan (its lead's brief says `stop after the plan: yes`,
or his "go alone, plan only" set `plan_only`) stays `planned` with his hold on the plan. Its one
place is the board's server's message in his Inbox, with the plan and the choices Build and Drop
(`model/owner/held.py`, `kind_of`; `addons/inbox/body.py`). His build (`lem task build`) or his
drop (`lem task move SLUG dropped`) moves the task, and the move clears the hold (`holds.left`).
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.task import holds
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.holds import OwnerWait
    from lem.records.record import Record
    from lem.records.task import Task

PLAN: OwnerWait = "plan"
LINE = "the owner reads the plan"
PLANNED = "planned"


def waits(task: Task) -> bool:
    """Whether the task waits for the owner's read of its plan now."""
    hold = task.hold
    return isinstance(hold, OwnerHold) and hold.on == PLAN


def refusal(task: Task) -> Refusal | None:
    """Why the plan of `task` may not wait for the owner's read now, or None: only a planned
    task with its plan recorded waits, and no other hold may be put aside for it."""
    slug, status = task.slug, task.status
    if status != PLANNED or task.plan is None:
        return Refusal(
            "not-planned",
            f"{slug} is {status} with no plan on record: only a planned task's plan waits "
            "for the owner's read",
            f"record the committed plan first: lem task planned {slug} --tasks N",
        )
    hold = task.hold
    if hold is None or waits(task):
        return None
    kind = str(hold.__struct_config__.tag)
    return Refusal(
        "held",
        f"{slug} is held ({kind}), and its plan waits for the owner's read only once "
        "nothing else holds it",
        f"lem task show {slug} says what holds it",
    )


def waiting(record: Record, *, now: Moment) -> Record:
    """The record with the owner's hold on its plan since `now`; a plan that waits for him
    already keeps its hold, so no later run moves its moment."""
    refused = refusal(record.task)
    if refused is not None:
        raise refused
    if waits(record.task):
        return record
    return holds.waiting(record, on=PLAN, line=LINE, now=now)
