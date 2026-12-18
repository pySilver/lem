"""What the review's stop offers the owner for the open must-fix of its round: the review agent's
proposed fix, its risk and the approved criterion that fix would change, each a key of the
must-fix (`review_must.Must`, kept in `Finding`), and Lem's recommendation from them.

The recommendation is a rule, not a model's verdict: Repair when each open must-fix of the round
has a fix and none of those fixes changes an approved criterion, since one Repair then sends
every fix to one builder inside what the owner approved. Else no recommendation, and the reason
names the first must-fix that keeps it. A round whose must-fix carry none of the three keys (a
review of the release before, or one that proposed nothing) offers nothing, and its question
stays as it was.
"""

from typing import TYPE_CHECKING

from lem.model.decisions.options import Recommended
from lem.model.landing import review_run

if TYPE_CHECKING:
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Finding

# The label of the stop's choice that the rule recommends, as the question writes it.
REPAIR = "Repair"
WHY = (
    "Each open must-fix has a proposed fix, and no fix changes an approved criterion, so one "
    "Repair sends every fix to one builder."
)
# Why the rule recommends no choice: the must-fix that keeps Repair from it, by its place.
NO_FIX = "`{0}` has no proposed fix"
CHANGES = "the fix of `{0}` would change criterion {1}, which only the owner approves"
# The one sentence of the rule's word, for the line of the stop's wait in the session.
RECOMMENDS = "Lem recommends Repair. {0}"
NO_CHOICE = "Lem recommends no choice, because {0}."


def must_of(landing: Landing) -> tuple[Finding, ...]:
    """The open must-fix of the round the review's stop waits on, the newest; none while the
    rule does not stop the task, and for a round of the release before with no list."""
    stop = review_run.stop(landing)
    if stop is None:
        return ()
    return review_run.rounds(landing)[stop.round - 1].must


def said(must: tuple[Finding, ...]) -> str | None:
    """The rule's word on `must` in one sentence: Repair with its reason, or no choice with the
    must-fix that keeps it; None for a round that offers nothing."""
    if not offered(must):
        return None
    kept = kept_by(must)
    return RECOMMENDS.format(WHY) if kept is None else NO_CHOICE.format(kept)


def offered(must: tuple[Finding, ...]) -> bool:
    """Whether a must-fix of the round carries a part of the review agent's offer."""
    return any(map(carries, must))


def fixes(must: tuple[Finding, ...]) -> bool:
    """Whether the review proposes a fix for a must-fix of the round, which his Repair sends."""
    return any(one.fix for one in must)


def carries(finding: Finding) -> bool:
    """Whether `finding` carries its proposed fix, its risk or the criterion it changes."""
    return bool(finding.fix or finding.risk) or finding.changes_criterion is not None


def kept_by(must: tuple[Finding, ...]) -> str | None:
    """Why Repair is not recommended: the first must-fix with no fix, or whose fix changes an
    approved criterion; None when every must-fix of the round has a fix inside them all."""
    for one in must:
        place = " ".join(one.where.split()).replace("`", "")
        if not one.fix:
            return NO_FIX.format(place)
        if one.changes_criterion is not None:
            return CHANGES.format(place, one.changes_criterion)
    return None


def recommended(must: tuple[Finding, ...]) -> Recommended | None:
    """Repair, with its reason, when the round offers a fix for each open must-fix and no fix
    changes an approved criterion; else None."""
    if not must or kept_by(must) is not None:
        return None
    return Recommended(label=REPAIR, why=WHY)
