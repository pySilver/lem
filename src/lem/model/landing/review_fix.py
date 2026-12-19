"""The repair the owner asked for at the review's stop, due until the reviewed change moves.

One answer starts one fix builder. While its span runs, the landing waits for it; once it ended
and the change did not move, its builder committed nothing, and the landing waits for the end of
that Repair with the builder's reason (`lem land repair SLUG --none REASON`), which gives the
stop back to the owner. A span counts from the stopped round's review, or from the end of an
earlier Repair of the same round, so a span of an earlier round's fix never counts.
"""

from typing import TYPE_CHECKING

from lem.model.landing import review_cover, review_run
from lem.model.landing.world import Due, Held
from lem.model.task.span_forms import REVIEW_FIX_JOB

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.record import Landing, StopAnswer
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record
    from lem.records.work import Span

STEP = "review-fix"
# The wait while the fix builder of his Repair works, and once it ended with no commit.
WORKS = (
    "a builder makes the fix the owner asked for at review round {0}: when it commits, lem "
    "land next {1} names the next round; when it commits nothing, lem land repair {1} --none "
    '"REASON" ends his Repair with the builder\'s reason'
)
NONE = (
    "the fix builder of the owner's Repair at review round {0} ended with no commit and no end "
    'of that Repair on record: lem land repair {1} --none "REASON" ends it with the builder\'s '
    "reason, and the stop's question goes back to the owner"
)


def unchanged(landing: Landing, world: World, review: Reviewed) -> bool:
    """Whether the tip still represents the reviewed change, including an empty commit."""
    if world.repair_same:
        return True
    checked = landing.checked
    return review_cover.covers(review, landing, world) or (
        checked is not None and checked.tip == review.tip and world.tree == checked.tree
    )


def since(landing: Landing, answer: StopAnswer, review: Reviewed) -> Moment:
    """The moment after which a span of the fix builder is the one of the Repair `answer`: the
    stopped round's review, or the end of an earlier Repair of that round."""
    ends = [
        one.ended.at
        for one in landing.answers
        if one.round == answer.round and one.ended is not None
    ]
    return max((review.at, *ends))


def builders(record: Record) -> tuple[Span, ...]:
    """The spans of the fix builder of the Repair that is due, oldest first; none with no
    Repair due."""
    landing = record.landing
    found = review_run.repairing(landing) if landing else None
    if landing is None or found is None:
        return ()
    after = since(landing, *found)
    return tuple(
        one
        for one in record.task.spans
        if one.name == "builder" and one.job == REVIEW_FIX_JOB and one.start > after
    )


def building(record: Record, world: World) -> bool:
    """Whether a fix builder of the Repair that is due started and the branch still holds the
    stopped change: its builder committed nothing yet, so the end with no commit is taken."""
    landing = record.landing
    found = review_run.repairing(landing) if landing else None
    if landing is None or found is None or not builders(record):
        return False
    return unchanged(landing, world, found[1])


def waited(slug: str, number: int, newest: Span) -> Due:
    """The wait of the task `slug` for the fix builder of the Repair at round `number`, whose
    newest span is `newest`: while it works, and once it ended with no commit."""
    said = WORKS if newest.end is None else NONE
    return Due(step="wait", why=said.format(number, slug))


def holds(record: Record, world: World) -> Held | Due:
    """Require the repair before the next review can read the same change; wait while its
    builder works, and for the end of his Repair once that builder committed nothing."""
    landing = record.landing
    found = review_run.repairing(landing) if landing else None
    if landing is None or found is None:
        return Held(why="no repair of a stopped review is due")
    answer, review = found
    if not unchanged(landing, world, review):
        return Held(why="the branch changed after the stopped review")
    spans = builders(record)
    if spans:
        return waited(record.task.slug, answer.round, spans[-1])
    return Due(
        step=STEP,
        why=f"the owner asked for the fix of review round {answer.round} before another review",
    )
