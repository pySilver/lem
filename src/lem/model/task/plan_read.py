"""The owner's read of a committed plan (`docs/plans/2026-12-05-one-question-one-place.md`,
criterion 4): a task that stops after its plan (its record says `plan_only`, which the open of a
plan only sets, and his "go alone, plan only" of Lem 0.4.26 set) stays `planned` with his hold on
the plan. Its one
place is the board's server's message in his Inbox, with the plan and the choices Build and Drop
(`model/owner/held.py`, `kind_of`; `addons/inbox/body.py`). His build (`lem task build`) or his
drop (`lem task move SLUG dropped`) moves the task, and the move clears the hold (`holds.left`).
The hold names the explainer page of the plan it accepted (`stop_pages.py`). While the stop
after review rounds that keep leaving a must-fix holds the task, the build waits for his answer
to it, and `lem land stop` puts the stop's hold in this one's place
(`model/landing/other_hold.first`).
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.task import holds, stop_pages
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.holds import Blocked, OwnerWait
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


def waiting(record: Record, *, now: Moment, explainer: str) -> Record:
    """The record with the owner's hold on its plan since `now`, which names the page
    `explainer` it accepted; a plan that waits for him already keeps its hold, so no later run
    moves its moment, and keeps its page, so another page is refused (`stop_pages.taken`)."""
    task = record.task
    refused = refusal(task)
    if refused is None and waits(task):
        refused = stop_pages.taken(task.hold, explainer)
    if refused is not None:
        raise refused
    if waits(task):
        return record
    return holds.waiting(record, on=PLAN, line=LINE, now=now, explainer=explainer)


def blocked(record: Record, *, hold: Blocked) -> Record:
    """The record with the block `hold` in place of a plan's wait whose page cannot be made:
    the wait's own checks hold for it, and a plan that waits already keeps its wait, whose
    message went."""
    task = record.task
    refused = refusal(task)
    if refused is None and waits(task):
        refused = stop_pages.unnamed(task.slug, "plan")
    if refused is not None:
        raise refused
    return stop_pages.held(record, hold=hold)
