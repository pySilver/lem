"""The run of review rounds that each left a must-fix, and the stop it makes
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 2).

Every answered review of the change counts, across the task's landings: those of the landings
that started over (`Landing.archived`) and those of this one (`Landing.reviews`, which a new
round of an open request keeps), in the order of their time, a gap round too. The rounds are
numbered across the task in that order, so "round 3" is the task's third answered review of the
change. A round with no must-fix ends the run. An attempt that no source answered and the read
of a conflict's resolution are no rounds: they neither count nor end it.

The stop is derived from the rounds and the owner's answers, never stored: while the run's
newest round is its third or later and no answer of his on the landing (`Landing.answers`) names
that round, the task waits for him. A hold alone could not stop the task, since every move of
the task clears it (`model/task/holds.py`); the hold is the stop's display
(`model/landing/review_stop.py`).

After the owner answers a stop on an open request that the release before proposed with
the stop's round on record, a new proposal is due (`answered_after_proposal`).
"""

from itertools import takewhile
from operator import attrgetter
from typing import TYPE_CHECKING

from lem.model.landing.world import Due
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.landing.record import Landing, StopAnswer
    from lem.records.landing.review import Reviewed

# The run of rounds with a must-fix that stops the task: the owner's yes of 2026-12-07 to "after
# three review rounds with must-fix items, the task stops and asks you", from an article he named
# ("If a check is still failing after three rounds, Claude stops and brings in a human"). His
# word, not a measurement.
STOP_AT = 3
# The new round of an open request whose fix the owner asked for (`repaired`).
AGAIN = (
    "the owner answered repair once more at round {0}: a new round for the fix of its "
    "must-fix"
)
FILED = (
    "the owner answered merge with the findings filed at round {0}: a new round for "
    "the proposal with those items"
)


class Round(Frozen, frozen=True, kw_only=True):
    """One answered review of the change: its number across the task, and its must-fix."""

    number: int
    must_fix: int


class Stop(Frozen, frozen=True, kw_only=True):
    """The stop: the round it waits on, and the must-fix count of each round of the run,
    oldest first."""

    round: int
    counts: tuple[int, ...]


def rounds(landing: Landing) -> tuple[Reviewed, ...]:
    """Every answered review of the change across the task's landings, in the order of their
    time: round N is the one at place N - 1."""
    both = (*landing.archived, *landing.reviews)
    answered = (one for one in sorted(both, key=attrgetter("at")) if one.answered)
    return tuple(one for one in answered if one.of == "change")


def numbered(landing: Landing) -> tuple[Round, ...]:
    """Every answered review of the change across the task's landings, in the order of their
    time, numbered from 1."""
    counts = (one.counts.must_fix for one in rounds(landing))
    return tuple(
        Round(number=place, must_fix=count)
        for place, count in enumerate(counts, start=1)
    )


def place(landing: Landing, review: Reviewed) -> int | None:
    """The number of `review` among the task's rounds (`rounds`), from 1, as the pull request
    and the board name it; None for a review that is no round: an attempt that no source
    answered, or a read of a resolution. A review is found by its moment, its attempt and its
    tip, so that the copy a journal entry keeps finds its round too."""
    key = (review.at, review.attempt, review.tip)
    found = (
        number
        for number, one in enumerate(rounds(landing), start=1)
        if (one.at, one.attempt, one.tip) == key
    )
    return next(found, None)


def first_after(landing: Landing, moment: Moment) -> int | None:
    """The number of the task's first round after `moment` (`rounds`); None while there is
    none."""
    numbered = enumerate(rounds(landing), start=1)
    after = (number for number, one in numbered if one.at > moment)
    return next(after, None)


def run(landing: Landing) -> tuple[Round, ...]:
    """The rounds in a row, the newest last, that each left a must-fix."""
    newest_first = takewhile(attrgetter("must_fix"), reversed(numbered(landing)))
    return tuple(reversed(tuple(newest_first)))


def stop(landing: Landing) -> Stop | None:
    """The stop, while the run's newest round is its third or later and no answer of the
    owner names that round; None otherwise."""
    found = run(landing)
    if len(found) < STOP_AT:
        return None
    newest = found[-1].number
    if any(answer.round == newest for answer in landing.answers):
        return None
    return Stop(round=newest, counts=tuple(one.must_fix for one in found))


def repairing(landing: Landing) -> tuple[StopAnswer, Reviewed] | None:
    """The latest Repair answer and its review, before another answered round."""
    if not landing.answers or landing.answers[-1].answer != "repair":
        return None
    answer = landing.answers[-1]
    found = rounds(landing)
    if not found or answer.round != len(found):
        return None
    return answer, found[-1]


def answered_after_proposal(landing: Landing) -> Due | None:
    """A new round when the owner answered a review stop after the proposal of an open
    request: the fix or the filed items need their own proposal."""
    proposed = landing.proposed
    if landing.phase != "open" or proposed is None or not landing.answers:
        return None
    newest = landing.answers[-1]
    if newest.at <= proposed.at:
        return None
    if newest.answer == "repair":
        return Due(step="start", why=AGAIN.format(newest.round))
    if newest.answer == "merge":
        return Due(step="start", why=FILED.format(newest.round))
    return None
