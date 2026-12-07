"""The page of a breaker's stop, or the block in the breaker's place (task 3 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): the page `lem decisions breaker` was given,
checked (`app/tasks/stop_page.py`), or, with no page and the skill that makes it not installed,
the `Blocked` hold written at once, so that the stop stands on a record a fresh lead reads, and
`breaker.md` and `handoff.md` stay where they are (`model/task/stop_pages.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.tasks import stop_page
from lem.model.decisions import breaker
from lem.model.task import stop_pages
from lem.records.holds import Blocked
from lem.store import guard, tasks

if TYPE_CHECKING:
    from lem.app.criteria.where import Here
    from lem.records.decisions import Breaker
    from lem.records.record import Record

# What `lem decisions breaker` makes: the breaker, or the block in its place.
type Stopped = Breaker | Blocked


def paged(here: Here, record: Record, name: str | None) -> str | Blocked:
    """The page `name` of the breaker of the task of `record`; or the block, written, when no
    page is named and the skill is not installed."""
    space = here.workspace
    page = stop_page.decided(here.folder, space.checkout, record.task, "breaker", name)
    guard.writable(space.state)
    if isinstance(page, Blocked):
        change = partial(blocked, hold=page)
        tasks.update(space.state, here.slug, change, record.revision)
    return page


def blocked(record: Record, *, hold: Blocked) -> Record:
    """The record with the block `hold` in place of a breaker whose page cannot be made: the
    breaker's own checks hold for it, so that no block stands where no breaker could."""
    breaker.trippable(record.task)
    return stop_pages.held(record, hold=hold)
