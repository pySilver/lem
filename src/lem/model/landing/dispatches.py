"""Each start of the merge agent, and the reply that counts from one alone.

Repeat the brief and its number only for the same tip, base, round, seat and criteria.
A reply names its dispatch. Only the newest dispatch of that tip and base can answer,
and only for the criteria its brief covered.
"""

from typing import TYPE_CHECKING

from lem.model.landing import dispatch_said, green_proof, merge_findings
from lem.records.base import Frozen, Moment, Sha
from lem.records.landing.propose import MergeDispatch
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.kernel.errors import Refusal
    from lem.records.record import Record

# A brief by the first twelve characters of its tip and base, its round and its dispatch.
BRIEF = f"{merge_findings.PREFIX}{{0:.12}}-{{1:.12}}-{{2}}-{{3}}.md"


class Pinned(Frozen, frozen=True, kw_only=True):
    """What a reply names of the start it answers: the tip and base of its brief, and the
    dispatch's number, as `lem land merge-review` printed them."""

    tip: Sha
    base: Sha
    dispatch: int | None


def current(landing: Landing, tip: str, base: str) -> MergeDispatch | None:
    """The newest dispatch of `tip` on `base` in the landing's round, or None."""
    found = [
        one
        for one in landing.dispatches
        if (one.tip, one.base, one.round) == (tip, base, landing.round)
    ]
    return found[-1] if found else None


def started(
    landing: Landing, read: tuple[str, str, str], now: Moment, digest: str
) -> MergeDispatch:
    """Give the reviewer a fresh brief if the seat or criteria changed."""
    tip, base, seat = read
    found = current(landing, tip, base)
    if found and found.seat == seat and found.criteria_digest == digest:
        return found
    # One past every dispatch of the landing, of any round, so that no two starts share one.
    number = len(landing.dispatches) + 1
    return MergeDispatch(
        number=number,
        tip=tip,
        base=base,
        round=landing.round,
        seat=seat,
        criteria_digest=digest,
        brief=BRIEF.format(tip, base, landing.round, number),
        at=now,
    )


def named_by(landing: Landing, pinned: Pinned) -> MergeDispatch | None:
    """The dispatch on record that a reply names, of the tip and base it names."""
    wanted = (pinned.dispatch, pinned.tip, pinned.base)
    found = (
        one for one in landing.dispatches if (one.number, one.tip, one.base) == wanted
    )
    return next(found, None)


def unknown(landing: Landing, slug: str, pinned: Pinned) -> Refusal:
    """The refusal of a reply that names no dispatch on record: no brief of its tip and base
    was written, or none of their dispatches has its number."""
    briefs = {(one.tip, one.base) for one in landing.dispatches}
    known = (pinned.tip, pinned.base) in briefs
    said = dispatch_said.unnamed if known else dispatch_said.unbriefed
    return said(slug, pinned)


def resolved(record: Record, pinned: Pinned) -> MergeDispatch | Refusal:
    """The dispatch a reply answers, or why it is refused: no brief of its tip and base was
    written, or it names no dispatch of them, or one that a later dispatch of the proposed tip
    took the place of. A dispatch of another tip than the proposed one is the step's to refuse
    (`old-tip`)."""
    landing = record.landing or Landing()
    named = named_by(landing, pinned)
    if named is None:
        return unknown(landing, record.task.slug, pinned)
    proposed = landing.proposed.tip if landing.proposed else None
    newest = current(landing, named.tip, named.base)
    if named.tip != proposed:
        return named
    if newest != named:
        return dispatch_said.stale(record.task.slug, named, newest)
    if named.criteria_digest != green_proof.criteria_digest(record.task):
        return dispatch_said.criteria(record.task.slug, named)
    return named
