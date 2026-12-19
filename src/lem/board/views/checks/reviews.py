"""The review on the tab Checks and review (`board_task.checks_tab` on `main`), which the
overview folds (`checks/glance.py`): each round with who answered, who was silent and why, the
profiles it ran and left out and the commit it read; then the proposal, green with what green
means, or not green with how many reasons or with the short read of changed output that its own
commits owe."""

from typing import TYPE_CHECKING

from lem.board.inputs.clock import stamp
from lem.board.inputs.names import plural
from lem.board.inputs.parts import Row
from lem.board.views import rounds
from lem.board.views.words import capital
from lem.model.landing import green, review_owed

if TYPE_CHECKING:
    from lem.board.views.world import World
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Named, Reviewed
    from lem.records.record import Record

# What green means, as the proposal says it.
GREEN = green.MEANS.replace("The checks", "the checks", 1)
SHORT = 7


def names(named: tuple[Named, ...]) -> str:
    """The reviewers by name."""
    return ", ".join(one.name for one in named)


def silent(named: Named) -> str:
    """A reviewer that gave no answer, and why."""
    return f"no answer from {named.name} ({named.why})"


def sub_of(review: Reviewed) -> str:
    """The line under a round: who answered, the silent, what ran and what was left out, and
    the commit it read."""
    answered = ", ".join(review.answered)
    parts = [f"answered: {answered}" if answered else "no source answered"]
    parts.extend(map(silent, review.silent))
    if review.ran:
        parts.append(f"ran {names(review.ran)}")
    if review.left_out:
        parts.append(f"left out {names(review.left_out)}")
    tip = review.tip[:SHORT]
    parts.append(f"on {tip}")
    return " · ".join(parts)


def round_row(world: World, landing: Landing, review: Reviewed, at: int) -> Row:
    """The attempt `at` of the review of `landing`, numbered from 0, with its head named by its
    round across the task (`rounds.head`)."""
    clean = rounds.verdict(review) == "clean"
    return Row(
        id=f"review-{at}",
        look="done" if clean else "bad",
        icon="check" if clean else "eye",
        head=rounds.line(review, landing),
        subs=(sub_of(review),),
        time=stamp(review.at, world.clock.now, world.clock.zone),
    )


def rows(world: World, landing: Landing) -> tuple[Row, ...]:
    """Each attempt of the review of `landing`, in order."""
    numbered = enumerate(landing.reviews)
    return tuple(round_row(world, landing, one, at) for at, one in numbered)


def proposal(world: World, record: Record) -> Row | None:
    """The proposal as a row: green with what green means, or not green with how many reasons,
    which the overview shows in view (`checks/glance.py`), or with the short read of changed
    output that its own commits owe (`review_owed.seen`)."""
    proposed = record.landing.proposed if record.landing else None
    if proposed is None:
        return None
    time = stamp(proposed.at, world.clock.now, world.clock.zone)
    if review_owed.seen(record):
        return Row(
            id="proposed",
            look="you",
            icon="triangle-exclamation",
            head="Proposed: not green",
            subs=(capital(review_owed.REASON),),
            time=time,
        )
    if proposed.green:
        return Row(
            id="proposed",
            look="done",
            icon="check",
            head="Proposed: green",
            subs=(GREEN,),
            time=time,
        )
    count = len(proposed.reasons)
    said = f"Proposed: not green, for {plural(count, 'reason')}" if count else None
    return Row(
        id="proposed",
        look="you",
        icon="triangle-exclamation",
        head=said or "Proposed: not green",
        time=time,
    )
