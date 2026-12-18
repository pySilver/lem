"""`lem land repair SLUG --none REASON` at the review's stop: the end of the owner's Repair whose
fix builder committed nothing (`model/landing/review_fix.py`).

It is taken beside the due step while a fix builder of his Repair started and the branch still
holds the stopped change, and that step is the wait of `review_fix.holds`: a commit moves the
change, and the due step is then the next round, so the end with no commit is refused for it.
In one write it ends the Repair with the builder's reason and its builder's span, and puts the
stop's hold back with that reason (`stop_answer.ended`): the stop's question goes back to the
owner, and the same answer starts no second builder. It takes no proof of his word.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import merge_step
from lem.kernel.errors import Refusal
from lem.model.landing import review_fix, stop_answer
from lem.records.base import Frozen
from lem.records.landing.record import Landing, StopAnswer

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.kernel.envelope import Envelope
    from lem.model.landing.world import Due, Verb

STEP: Verb = "repair"


class Ended(Frozen, frozen=True, kw_only=True):
    """His Repair at the stop as it is on record after its fix builder ended with no
    commit."""

    answer: StopAnswer


def ending(context: Context, due: Due) -> bool:
    """Whether the end of his Repair with no commit is taken beside the due step `due`: a fix
    builder of it started, the branch still holds the stopped change, and `due` is the wait
    of `review_fix.holds`."""
    record, world = context.record, context.world
    if not review_fix.building(record, world):
        return False
    return due == review_fix.holds(record, world)


def noned(context: Context, *, why: str) -> Ended:
    """End his Repair at the stop with no commit, for the fix builder's reason `why`, with
    its span and the stop's hold back, in one write."""
    record = context.record
    reason = why.strip()
    if not reason:
        slug = record.task.slug
        raise Refusal(
            "repair-reason",
            f"the end of the owner's Repair at the stop of {slug} needs the fix builder's "
            "reason",
            "give the builder's reason, in its words, with --none REASON",
        )
    now = context.world.now
    made = context.write(record, partial(stop_answer.ended, why=reason, now=now))
    return Ended(answer=(made.landing or Landing()).answers[-1])


def said(outcome: object, _due: Due) -> str | None:
    """The session's line of the end of his Repair at the stop with no commit."""
    if not isinstance(outcome, Ended):
        return None
    answer = outcome.answer
    why = answer.ended.why if answer.ended else ""
    return (
        f"the fix of the owner's Repair at review round {answer.round} made no commit: "
        f"{why}. The stop's question goes back to the owner with that reason."
    )


def run(folder: Path, slug: str, why: str) -> Envelope:
    """`lem land repair SLUG --none REASON` at the review's stop."""
    hooks = merge_step.Hooks(admits=ending, said=said)
    return merge_step.landed(folder, slug, STEP, partial(noned, why=why), hooks)
