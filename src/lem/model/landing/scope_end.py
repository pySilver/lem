"""The end of a review round as out of scope (`lem land scope`).

Before its first edit, the fix builder of a round judges the fix of each of the round's
must-fix. When the fix of one of them would change an approved criterion, bring a new risk that
needs the owner's consent, or take a step that cannot be undone, it makes no edit for any of
them, and its reply ends the round with that reason. The session records the end; Lem does not
judge it. The request then goes on to the owner, not green, with the reason
(`review_due.used`), and no further round is due for that round's must-fix.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.landing import review_run
from lem.records.landing.record import Landing, ScopeEnd

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

CODE = "scope-round"


def of(landing: Landing, review: Reviewed) -> ScopeEnd | None:
    """The end its fix builder gave the round `review`: the newest end recorded after that
    round; None when there is none. A round answered after the end has no end of its own."""
    after = (one for one in reversed(landing.scope_ends) if one.at > review.at)
    return next(after, None)


def newest(landing: Landing) -> ScopeEnd | None:
    """The end of the task's newest round, when that round left a must-fix and its fix
    builder ended it as out of scope; None otherwise."""
    found = review_run.rounds(landing)
    if not found or not found[-1].counts.must_fix:
        return None
    return of(landing, found[-1])


def refused(record: Record, number: int) -> Refusal | None:
    """Why round `number` cannot end as out of scope: it is not the task's newest round
    (`review_run.rounds`), it left no must-fix, or it ended so already; None otherwise."""
    why = wrong(record.landing or Landing(), number)
    if why is None:
        return None
    slug = record.task.slug
    return Refusal(
        CODE, f"lem land scope {slug}: {why}", f"lem land next {slug} names what is due"
    )


def wrong(landing: Landing, number: int) -> str | None:
    """Why round `number` of `landing` cannot end as out of scope; None when it can."""
    found = review_run.rounds(landing)
    if number != len(found):
        return f"round {number} is not the newest round of the review: that is {len(found)}"
    if not found[-1].counts.must_fix:
        return f"round {number} left no must-fix"
    if of(landing, found[-1]) is not None:
        return f"round {number} ended as out of scope already"
    return None


def ended(record: Record, number: int, why: str, now: Moment) -> Record:
    """The record with round `number` ended as out of scope for the reason `why`."""
    landing = record.landing or Landing()
    made = ScopeEnd(round=number, why=why, at=now)
    changed = replace(landing, scope_ends=(*landing.scope_ends, made))
    return replace(record, landing=changed)
