"""The review's stop that holds a task's row in the Inbox (`model/landing/review_stop.py`): the
kind of its question (`stops.kind_of`), the parts under it (`stop_parts.under`) and its
recommendation (`recommend.stop`) all read it here."""

from typing import TYPE_CHECKING

from lem.model.landing import review_run, review_stop, stop_offer
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.records.holds import Blocked
    from lem.records.landing.review import Finding
    from lem.records.record import Record


def review(found: RowFacts) -> tuple[review_run.Stop, Blocked] | None:
    """The review's stop that holds the task: the rule's stop and its hold, while the hold on
    the task is of the round the stop waits on; None for any other row, so the row keeps the
    words of a block."""
    if found.row.kind != "blocked":
        return None
    return current(found.look.record)


def must(found: RowFacts) -> tuple[Finding, ...]:
    """The open must-fix of the round the review's stop that holds the task waits on, the
    newest; none for any other row, and for a round of the release before with no list."""
    if review(found) is None:
        return ()
    return stop_offer.must_of(found.look.record.landing or Landing())


def current(record: Record) -> tuple[review_run.Stop, Blocked] | None:
    """The review stop that still holds this task."""
    if review_stop.waiting(record.task) is None:
        return None
    stop = review_run.stop(record.landing or Landing())
    if stop is None:
        return None
    hold = review_stop.current(record.task, stop)
    return None if hold is None else (stop, hold)
