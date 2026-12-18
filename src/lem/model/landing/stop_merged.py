"""The owner's answer "merge with the findings filed" to the stop after review rounds that keep
leaving a must-fix: the answer that holds, the items of the round's must-fix, and what the
review's row says of them.

The answer holds while it names the task's newest answered round (`merged`): a later round is a
new review, which his answer did not see. File each must-fix by defect (`filing_place.itemized`)
so a retry after a refused push finds its item again.

Use `Reviewed.lowered` for one item per file with a rejected bar. Only a must-fix titled
"lowered bar in FILE" can stand for it, since another defect may share the file.

The must-fix stays open. `chosen` holds the review row while that attempt still covers the tip
(`review_cover.covers`). Name his choice and each item, still not green.
"""

import itertools
from functools import partial
from typing import TYPE_CHECKING

from lem.model.landing import bar, filing_place, filing_plan, review_cover, review_run
from lem.model.landing.filing import Placed
from lem.model.landing.world import Held
from lem.records.landing.record import Landing
from lem.records.landing.review import Finding

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.record import StopAnswer
    from lem.records.landing.review import Named, Reviewed
    from lem.records.record import Record

# The opening of the words that name his choice: the review's row and its must-fix reason.
CHOSE = "the owner chose to merge with"
# The title of the must-fix of a file's lowered bars, in the form step 7 of the review's
# prompt gives it.
BAR_TITLE = "lowered bar in {0}"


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


def told(lowered: Named) -> str:
    """One lowered bar in the run of its file's item: what it is, the builder's reason and the
    review's sentence."""
    return f"{lowered.what}: {bar.said(lowered)}"


def bar_finding(review: Reviewed, place: int, group: bar.Group) -> Finding:
    """The must-fix of the lowered bars of one file that no must-fix of `review` names by the
    bar's title: numbered `bN.P` beside the review's `mN.P`, with each entry whose reason the
    review does not hold as its run."""
    each = "; ".join(map(told, group.rejected))
    return Finding(
        id=f"b{review.attempt}.{place}",
        level="must-fix",
        where=group.name,
        title=BAR_TITLE.format(group.name),
        what=f"The review does not hold the builder's reason for: {each}",
        against="over",
    )


def bar_files(review: Reviewed) -> dict[str, bar.Group]:
    """Each file whose lowered bars `review` does not all hold, by the title of its
    must-fix; none while the review did not judge the bar."""
    groups = bar.grouped(review.lowered) if review.bar_listed else ()
    return {BAR_TITLE.format(one.name): one for one in groups if not one.holds}


def to_file(review: Reviewed) -> tuple[Finding, ...]:
    """The must-fix of `review` that its merge answer files: each of `must`, in its order,
    then the must-fix of each file whose lowered bars the review does not all hold that no
    must-fix names by the bar's title, backticks aside."""
    files = bar_files(review)
    found: list[Finding] = []
    for finding in review.must:
        files.pop(finding.title.replace("`", ""), None)
        found.append(finding)
    made = partial(bar_finding, review)
    found.extend(map(made, itertools.count(1), files.values()))
    return tuple(found)


def filed(landing: Landing, review: Reviewed) -> tuple[str, ...]:
    """The path of each item a must-fix of `review` was filed as, in its order."""
    ids = {one.id for one in to_file(review)}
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
    """The place of each must-fix of `review` that the answer files (`to_file`), the round the
    owner's answer names, and the items to write for them: one with `worth: later` each, or the
    item that holds it already, which a run before this one wrote."""
    seen = seen_of(record, review, today)
    waiting = tuple((review, one) for one in to_file(review))
    places: list[filing_plan.Place] = []
    for _, finding in waiting:
        places.append(filing_place.itemized(finding, shelf, seen, None))
        shelf = filing_plan.shelved(shelf, places[-1][1])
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
