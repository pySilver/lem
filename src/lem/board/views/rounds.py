"""A review round as the board says it (`board_model.review_line` on `main`): which round, its
kind, its verdict, and its counts of findings by level.

A round is named by its place across the task (`review_run.place`), the number the pull request
gives it too (`app/landing/pr_reviews.py`), never by `Reviewed.attempt`, which counts the
attempts that no source answered; such an attempt is named as one with no round."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.landing import review_run

if TYPE_CHECKING:
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Reviewed

# The three kinds of review, in the words of the landing.
KIND = MappingProxyType(
    {
        "read": "one read",
        "round": "a round with the profiles that fit",
        "full": "the project's full set",
    }
)
MUST_FIX = "must-fix"
# An attempt that no source answered, which is no round.
NO_ROUND = "attempt with no round"


def counts(review: Reviewed) -> tuple[int, int, int]:
    """The review's findings: must-fix, should, nit."""
    found = review.counts
    return found.must_fix, found.should, found.nit


def verdict(review: Reviewed) -> str:
    """The result of an answered review, or that nobody reviewed it."""
    if not review.answered:
        return "not reviewed"
    return MUST_FIX if counts(review)[0] else "clean"


def named(review: Reviewed, landing: Landing) -> str:
    """`round 2` by the review's place across the task, or an attempt with no round."""
    place = review_run.place(landing, review)
    return NO_ROUND if place is None else f"round {place}"


def head(review: Reviewed, landing: Landing) -> str:
    """`round 2`, an attempt with no round, the later run's output, or the conflict's
    resolution."""
    if review.later_run is not None:
        return "the later run’s output"
    if review.of == "resolution":
        return "the conflict’s resolution"
    return named(review, landing)


def line(review: Reviewed, landing: Landing) -> str:
    """`round 1, a round with the profiles that fit: must-fix, 1 must-fix, 1 should, 0
    nit`."""
    must, should, nit = counts(review)
    kind = KIND[review.kind]
    said = f"{verdict(review)}, {must} must-fix, {should} should, {nit} nit"
    return f"{head(review, landing)}, {kind}: {said}"
