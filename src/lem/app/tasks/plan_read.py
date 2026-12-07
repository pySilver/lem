"""`lem task plan-waits`: the committed plan of a planned task waits for the owner's read, as his
hold on the plan, whose question the board's server sends to his Inbox (`model/task/plan_read.py`).
The hold's place is task 1's rule's (`alone_read.hold_placed`): a plan's wait is no talk, so its
place is the Inbox.

The lead's summary of the plan comes with it, checked and copied into the task's folder before
the hold (`plan_summary.py`): no summary, no hold. So does the explainer page of the plan, which
the hold names (`stop_page.py`): no page, no hold, and with the skill that makes it not installed
the task is blocked in its place."""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.tasks import alone_read, plan_summary, release, stop_page
from lem.kernel import clock
from lem.model.task import plan_read, stop_pages
from lem.records.base import Frozen
from lem.records.holds import Blocked, Hold
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment
    from lem.records.record import Record


class Waits(Frozen, frozen=True, kw_only=True):
    """The task whose plan waits for the owner's read: its slug, its plan file, and his hold;
    or, blocked (`blocked`), the block in the hold's place, whose page cannot be made."""

    slug: str
    plan: str | None
    hold: Hold | None
    blocked: bool = False


def placed(record: Record, *, now: Moment, explainer: str) -> Record:
    """The record with the owner's hold on its plan, which names the page `explainer`, and
    the place of a hold this write put."""
    waiting = plan_read.waiting(record, now=now, explainer=explainer)
    return alone_read.hold_placed(record.task, waiting)


def waits(
    workspace: places.Workspace, slug: str, summary: Path, explainer: str | None
) -> Waits:
    """Hold the planned task `slug` for the owner's read of its plan, with the lead's summary
    of the file `summary` checked and copied into the task's folder first, and the hold
    naming the page `explainer`. A plan that waits for him already keeps its hold, its moment
    and its page, refuses another page, and takes the new summary: when its text differs, the
    board's server withdraws the message he reads and sends one with the new summary
    (`addons/inbox/rules.py`); the same text sends nothing. With no page and its skill not
    installed, the task is blocked instead."""
    record = release.checked(workspace.state, slug)
    page = paged(workspace, record, explainer)
    if isinstance(page, Blocked):
        return blocked(workspace, record, page)
    plan_summary.kept(workspace.state, slug, summary)
    if not plan_read.waits(record.task):
        change = partial(placed, now=clock.now(), explainer=page)
        record = tasks.update(workspace.state, slug, change, record.revision)
    return waited(record)


def paged(
    workspace: places.Workspace, record: Record, explainer: str | None
) -> str | Blocked:
    """The page `explainer` the plan of the task of `record` takes, or the block in its place
    (`stop_page.decided`); refused for a task whose plan may not wait now, and for another page
    than the one a plan that waits took."""
    task = record.task
    refused = plan_read.refusal(task)
    if refused is not None:
        raise refused
    folder = places.task_folder(workspace.state, task.slug)
    page = stop_page.decided(folder, workspace.checkout, task, "plan", explainer)
    if isinstance(page, str) and plan_read.waits(task):
        refused = stop_pages.taken(task.hold, page)
    if refused is not None:
        raise refused
    return page


def blocked(workspace: places.Workspace, record: Record, hold: Blocked) -> Waits:
    """Block the task of `record` with `hold`, in the place of its plan's wait."""
    change = partial(plan_read.blocked, hold=hold)
    slug = record.task.slug
    return waited(
        tasks.update(workspace.state, slug, change, record.revision), blocked=True
    )


def waited(record: Record, *, blocked: bool = False) -> Waits:
    """What the command prints of the task of `record` as its write left it."""
    task = record.task
    plan = task.plan.path if task.plan else None
    return Waits(slug=task.slug, plan=plan, hold=task.hold, blocked=blocked)
