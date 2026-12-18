"""The saved answers of the current review of a place, a repository's or the scan's in Lem's home
folder, whoever saved them: `lem proposals review` and `lem scan review` give them as `answers`.

A session that waits for the owner's reply says each of his answers in the review's thread. The
board's look often saves his picks before that session wakes, and then the read of the command
saves nothing; so the answers come from the questions of `review/sent.json` as they stand, each in
the form of a read's own result (`review_picks.outcome_of`): a pick taken, with the item path of a
Keep, or an answer not taken, with why.
"""

from typing import TYPE_CHECKING

from lem.addons.proposals import review_picks
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.proposals.review_sent import Asking, Entry


class Asked(Frozen, frozen=True, kw_only=True):
    """A question of a review that holds a saved answer: the number of its review, its key, the
    finding it asks, and that finding's checkout in the scan's review, None in a
    repository's."""

    review: int
    key: str
    finding: str
    checkout: str | None = None


class Answers(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """Each saved answer of the current review: each pick taken, and each answer not taken,
    with why."""

    picks: tuple[review_picks.Took, ...] = ()
    not_taken: tuple[review_picks.NotTaken, ...] = ()


def answers_of(state: Path, current: Entry | None) -> Answers:
    """Each answer saved on a question of the review `current` of the place whose folder is
    `state`; none with no current review."""
    if current is None:
        return Answers()
    every = tuple(
        review_picks.outcome_of(state, (asked_of(current, one), one.pick))
        for one in current.findings
        if one.pick is not None
    )
    return Answers(
        picks=tuple(one for one in every if isinstance(one, review_picks.Took)),
        not_taken=tuple(one for one in every if isinstance(one, review_picks.NotTaken)),
    )


def asked_of(entry: Entry, one: Asking) -> Asked:
    """The question `one` of the review `entry`, as a read's result names it."""
    return Asked(
        review=entry.number,
        key=one.key or "",
        finding=one.finding,
        checkout=one.checkout,
    )
