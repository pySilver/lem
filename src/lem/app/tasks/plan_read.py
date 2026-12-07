"""`lem task plan-waits`: the committed plan of a planned task waits for the owner's read, as his
hold on the plan, whose question the board's server sends to his Inbox (`model/task/plan_read.py`).
The hold's place is task 1's rule's (`alone_read.hold_placed`): a plan's wait is no talk, so its
place is the Inbox.

The lead's summary of the plan comes with it, checked and copied into the task's folder before
the hold (`plan_summary.py`): no summary, no hold."""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.tasks import alone_read, plan_summary, release
from lem.kernel import clock
from lem.model.task import plan_read
from lem.records.base import Frozen
from lem.records.holds import Hold
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.store.places import Workspace


class Waits(Frozen, frozen=True, kw_only=True):
    """The task whose plan waits for the owner's read: its slug, its plan file, and his hold."""

    slug: str
    plan: str | None
    hold: Hold | None


def placed(record: Record, *, now: Moment) -> Record:
    """The record with the owner's hold on its plan, and the place of a hold this write put."""
    return alone_read.hold_placed(record.task, plan_read.waiting(record, now=now))


def waits(workspace: Workspace, slug: str, summary: Path) -> Waits:
    """Hold the planned task `slug` for the owner's read of its plan, with the lead's summary
    of the file `summary` checked and copied into the task's folder first. A plan that waits
    for him already keeps its hold and its moment, and takes the new summary: when its text
    differs, the board's server withdraws the message he reads and sends one with the new
    summary (`addons/inbox/rules.py`); the same text sends nothing."""
    record = release.checked(workspace.state, slug)
    refused = plan_read.refusal(record.task)
    if refused is not None:
        raise refused
    plan_summary.kept(workspace.state, slug, summary)
    if not plan_read.waits(record.task):
        change = partial(placed, now=clock.now())
        record = tasks.update(workspace.state, slug, change, record.revision)
    task = record.task
    plan = task.plan.path if task.plan else None
    return Waits(slug=slug, plan=plan, hold=task.hold)
