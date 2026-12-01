"""The merge agent's review on the Overview of a careful task it merged (the list of what
merged, the owner's pick A1 of 2026-11-30): the review of the read the merge followed, from
that read's own file. A task the owner merged, a change that is not careful, and a read of Lem
0.4.3, which names no file of its own, have no such card."""

from typing import TYPE_CHECKING

from lem.board.inputs.task.cards import Review
from lem.board.views.panel import review as open_review
from lem.model.landing import merged_read
from lem.store.retention import careful_merge

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World
    from lem.records.landing.propose import MergeRead

HEAD = "The merge review · the merge agent merged it"


def review(world: World, seen: Seen) -> Review | None:
    """The review the careful merge of the task of `seen` followed, or None."""
    read = followed(seen)
    if read is None or read.review is None:
        return None
    text = seen.text(read.review)
    if text is None:
        return None
    slug = seen.record.task.slug
    return Review(
        calls=False,
        head=HEAD,
        why=read.why,
        at=open_review.written(world, read),
        text=open_review.reviewed(world, seen, text),
        artifact=open_review.artifact(world, slug, read.review),
    )


def followed(seen: Seen) -> MergeRead | None:
    """The read the careful merge of the merge agent followed, or None."""
    landing = seen.record.landing
    if landing is None or not careful_merge.merged_careful(seen.record):
        return None
    return merged_read.followed(landing)
