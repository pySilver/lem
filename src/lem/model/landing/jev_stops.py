"""Where Jev's read of a finding called under the bar stops a step
(`docs/plans/2026-12-06-jev-worth-before-the-last-review.md`, task 2).

Before the review reads the tip, the review's read stops an item the branch adds with
`worth: no` that Jev reads as over the bar once, and again while the item gives no reason: its
change of `worth`, or its reason, is then a commit the review reads. At `propose`, after the last
review, a finding stops the step once only, and the refusal names no commit
(`propose_jev.blocked`, `propose_jev.refused`).
"""

from typing import TYPE_CHECKING, NamedTuple

from lem.kernel.errors import Refusal
from lem.model.landing import propose_jev

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.landing.review import JevRead


class Stops(NamedTuple):
    """Which read of a finding stops a step, with its score, and the step's refusal."""

    blocks: Callable[[propose_jev.Asked, JevRead], float | None]
    refuses: Callable[[str, dict[str, float]], Refusal]


def held_back(finding: propose_jev.Asked, read: JevRead) -> float | None:
    """The score that stops the review's read, on its first refusal or while the item gives no
    reason."""
    if read.refused and finding.reason:
        return None
    score = read.score
    return score if score is not None and score >= propose_jev.OVER_AT else None


def refused_at_read(slug: str, over: dict[str, float]) -> Refusal:
    """The review's read's refusal, with the score of each item that stops it, before the review
    reads the tip."""
    said = propose_jev.refused(slug, over)
    return Refusal(
        said.code,
        f"{said.why}; the review reads the tip once each item's worth is settled",
        "look at the item again: make it `worth: later` in a commit, or keep `worth: no` with "
        f"its `Decided against:` line; then lem land next {slug}, which names the checks "
        "after a commit, and the read again; Jev is not asked again about it",
    )


AT_PROPOSE = Stops(blocks=propose_jev.blocked, refuses=propose_jev.refused)
BEFORE_REVIEW = Stops(blocks=held_back, refuses=refused_at_read)
