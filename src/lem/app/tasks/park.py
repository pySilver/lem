"""The resume of a parked task: the owner's word to bring it back as it was
(`stages/park.md`).

No command of this release parks a task; a task parked with a release before keeps its hold
`parked` until his resume or his drop. On resume a breaker gets a new question, which offers
his help, his start again or his drop.
"""

from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.kernel import clock
from lem.model.task import holds
from lem.records import base
from lem.records import holds as hold_types
from lem.store import places, tasks

if TYPE_CHECKING:
    from lem.records.record import Record


class Resumed(base.Frozen, frozen=True, kw_only=True):
    """What a resume did: the task it brought back or opened, how, from which task, its
    status, the breaker that waits again, and what the owner reads."""

    task: str
    resumed: str
    status: str | None = None
    origin: str | None = msgspec.field(default=None, name="from")
    branch: str | None = None
    breaker: int | None = None
    missing: str | None = None
    says: str


def brought_back(where: places.Workspace, record: Record) -> Resumed:
    """Bring a parked task back with the hold its park put aside."""
    slug = record.task.slug
    hold = record.task.hold
    before = hold.held if isinstance(hold, hold_types.Parked) else None
    change = partial(holds.resumed, before=before, now=clock.now())
    tasks.update(where.state, slug, change, record.revision)
    breaker = before.number if isinstance(before, hold_types.BreakerHold) else None
    return Resumed(
        task=slug,
        resumed="parked",
        status=record.task.status,
        breaker=breaker,
        says=f"{slug} goes on in its own worktree from where it was put aside",
    )
