"""The facts behind questions that stop a task."""

from typing import TYPE_CHECKING, TypeIs

from lem.addons.inbox import review_hold
from lem.records.decisions import Breaker
from lem.records.holds import BreakerHold, OwnerHold

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.records.holds import Blocked


def breaker(found: RowFacts) -> str:
    """Use the matching breaker's summary, with the reason and the owner's options."""
    decision = current(found)
    if decision is not None:
        return f"{decision.what} Give the next step with Help."
    return found.row.why or found.look.record.task.ask


def what(found: RowFacts) -> str:
    """What stopped the task: the summary of the breaker that holds it, or the row's line."""
    decision = current(found)
    if decision is not None:
        return decision.what
    return found.row.why or found.look.record.task.ask


def current(found: RowFacts) -> Breaker | None:
    """Find the document and summary of the breaker that still holds."""
    task = found.look.record.task
    hold = task.hold
    if isinstance(hold, BreakerHold):
        for decision in reversed(task.decisions):
            if matches(decision, hold):
                return decision
    return None


def explainer_of(found: RowFacts, kind: str) -> str | None:
    """The explainer page that the stop of `found` accepted: the breaker's that holds, or the
    plan's that waits (`model/task/stop_pages.py`); None for another kind, and for a stop that
    names none: a plan's wait put with no page, or a stop of the release before."""
    if kind == "breaker":
        decision = current(found)
        return None if decision is None else decision.explainer
    hold = found.look.record.task.hold
    if kind == "plan" and isinstance(hold, OwnerHold):
        return hold.explainer
    return None


def matches(decision: object, hold: BreakerHold) -> TypeIs[Breaker]:
    """Whether this is the breaker that still holds the task."""
    return isinstance(decision, Breaker) and decision.id == hold.number


def block(slug: str, hold: Blocked) -> str:
    """The block and its next step, including the owner's drop command."""
    return f"{hold.why} {hold.fix} The owner can also run /lem drop {slug}."


def kind_of(found: RowFacts) -> str:
    """The kind of the row's question: `stop` for the block of the review's stop
    (`review_hold.review`), else the row's kind."""
    return found.row.kind if review_hold.review(found) is None else "stop"
