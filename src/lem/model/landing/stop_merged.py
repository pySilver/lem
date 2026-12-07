"""The owner's answer "merge with the findings filed" to the stop after review rounds that keep
leaving a must-fix (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 5): the
answer that holds, the items of the round's must-fix, and what the review's row says of them.

The answer holds while it names the task's newest answered round (`merged`): a later round is a
new review, which his answer did not see. Each must-fix of that round, as its review listed it
(`Reviewed.must`), is one item of the backlog folder with `worth: later`, in the item format and
by the writer of `lem land file` (`filing_place.itemized`), so that a second answer after a
refused push finds each item it wrote by its defect and writes none twice (`placed`).

The must-fix stays open. While the answer holds and the newest attempt of the landing is that
round and covers the tip, which the commit of the items keeps by Git's proof
(`review_cover.covers`), the review's row holds, not green (`chosen`), whatever the count of
rounds of the landing; the must-fix reason of that review names his choice and each item
(`words`, which `green_review.fixes` reads).
"""

from typing import TYPE_CHECKING

from lem.model.landing import filing_place, filing_plan, review_cover, review_run
from lem.model.landing.filing import Placed
from lem.model.landing.world import Held
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.record import StopAnswer
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

# The opening of the words that name his choice: the review's row and its must-fix reason.
CHOSE = "the owner chose to merge with"


def merged(landing: Landing) -> StopAnswer | None:
    """The owner's newest answer "merge with the findings filed", while it names the task's
    newest answered round; else None."""
    found = review_run.numbered(landing)
    if not found:
        return None
    newest = found[-1].number
    answers = (one for one in reversed(landing.answers) if one.answer == "merge")
    return next((one for one in answers if one.round == newest), None)


def answered(landing: Landing) -> Reviewed | None:
    """The review of the round the owner's merge answers, while that answer holds."""
    answer = merged(landing)
    if answer is None:
        return None
    return review_run.rounds(landing)[answer.round - 1]


def filed(landing: Landing, review: Reviewed) -> tuple[str, ...]:
    """The path of each item a must-fix of `review` was filed as, in its order."""
    ids = {one.id for one in review.must}
    return tuple(
        one.path
        for one in landing.filed
        if one.finding in ids and one.disposition == "item" and one.path
    )


def seen_of(record: Record, review: Reviewed, today: str) -> filing_place.Seen:
    """Where the must-fix of `review` were found: its round across the task, the task, the
    day of the review, and the day they are filed."""
    rounds = review_run.rounds(record.landing or Landing())
    return filing_place.Seen(
        round=rounds.index(review) + 1,
        slug=record.task.slug,
        day=review.at.date().isoformat(),
        today=today,
        must=True,
    )


def placed(
    record: Record, review: Reviewed, shelf: filing_place.Shelf, today: str
) -> Placed:
    """The place of each must-fix of `review`, the round the owner's answer names, and the
    items to write for them: one with `worth: later` each, or the item that holds it already,
    which a run before this one wrote."""
    seen = seen_of(record, review, today)
    places: list[filing_plan.Place] = []
    for finding in review.must:
        places.append(filing_place.itemized(finding, shelf, seen, None))
        shelf = filing_plan.shelved(shelf, places[-1][1])
    waiting = tuple((review, one) for one in review.must)
    return Placed.made(waiting, places, set())


def chosen(record: Record, world: World) -> Held | None:
    """The review's row, held and not green, while the owner's merge answer holds, the newest
    attempt of the landing is the round it names, and that round covers the tip; else None."""
    landing = record.landing or Landing()
    review = answered(landing)
    newest = landing.reviews[-1] if landing.reviews else None
    if review is None or newest != review:
        return None
    if not review_cover.covers(review, landing, world):
        return None
    count = review.counts.must_fix
    return Held(why=f"{CHOSE} {count} must-fix filed")


def words(landing: Landing, review: Reviewed) -> str | None:
    """The words of the must-fix reason of `review` when it is the round the owner's merge
    answer names: his choice, and each item; else None."""
    answer = merged(landing)
    if answer is None or answered(landing) != review:
        return None
    paths = ", ".join(f"`{path}`" for path in filed(landing, review))
    count = review.counts.must_fix
    return (
        f"{CHOSE} the {count} must-fix of review round {answer.round} open, each filed as a "
        f"backlog item: {paths}"
    )
