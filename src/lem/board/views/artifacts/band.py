"""The merge review at the top of the Artifacts page: its verdict with its facts as a strip
(`strip.py`), the pull request beside it, and what happens or happened in plain words, which come
from the task's record and never from the file alone (Lem's read 1a; decision 10).

A call with a `Gap:` line goes to a builder, a merge with `Base: another round.` goes back to
the checks, and an open task's file can be of an earlier tip, so the words are:

- for an open task, the words of the head of the Overview's card of the review that follow
  its label "The merge review", which the page prints once (`panel/review.py`, `asked`),
  over the read that counts (`mergeread.another_round`, `merging.counted`); with no read that
  counts, the cause from the record with no words of action: an earlier tip when the newest
  read's tip is not the proposed one, or a moved base when only the base moved under a `merge`
  read of the same tip (`model/landing/kept_read.py`, `kept`);
- for a landed task, who merged it (`landing.merged.by`);
- for any other task, none.

The review's own first line stays under the words as its words.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs.names import pull_link
from lem.board.inputs.task.artifacts import Band, Whole
from lem.board.views.artifacts import strip, whole
from lem.board.views.panel import review
from lem.model.landing import mergeread
from lem.model.owner import merging

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World
    from lem.records.landing.propose import MergeRead
    from lem.records.landing.record import Landing

WHOLE = "The whole merge review"
EARLIER = "The review is of an earlier tip of the branch."
MOVED = "The base moved under the review’s tip since it was written."
MERGED = MappingProxyType(
    {"merger": "The merge agent merged it.", "owner": "You merged it."}
)


def review_of(world: World, seen: Seen) -> Band | Whole | None:
    """The merge review of the task: its band, or its text whole when its first line is no
    verdict or the board has no text of it; None when the task has none."""
    if review.NAME not in seen.files:
        return None
    text = seen.text(review.NAME)
    parts = None if text is None else strip.parts_of(text)
    if parts is None:
        return whole.whole_of(world, seen, review.NAME)
    landing = seen.record.landing
    pull = landing.pull if landing else None
    return Band(
        word=parts.word,
        said=said_of(seen),
        first=parts.first,
        lines=parts.lines,
        facts=parts.facts,
        moved=parts.moved,
        pull=pull_link(pull) if pull else None,
        whole=whole.link_of(world, seen, review.NAME, WHOLE),
    )


def said_of(seen: Seen) -> str | None:
    """What happens or happened to the task's merge, in plain words, from its record."""
    record = seen.record
    landing = record.landing
    if landing is None:
        return None
    if record.task.status == "landed":
        merged = landing.merged
        return MERGED[merged.by] if merged else None
    if record.task.status != "open":
        return None
    again = mergeread.another_round(landing)
    look = seen.merge_look()
    if (again or merging.counted(look)) is None:
        return cause_of(landing, look.basis.tree)
    return review.asked(look, again=again is not None)[1]


def cause_of(landing: Landing, tree: str | None) -> str | None:
    """Why no read counts for the proposed tip: the newest read is of an earlier tip, or the
    base moved under a `merge` read of the same tip; None for any other cause."""
    newest = newest_of(landing)
    if newest is None:
        return None
    proposed = landing.proposed
    if proposed is None or newest.tip != proposed.tip:
        return EARLIER
    if newest.verdict == "merge" and newest.base_tree != tree:
        return MOVED
    return None


def newest_of(landing: Landing) -> MergeRead | None:
    """The newest settled read of any tip."""
    found = [read for read in landing.reads if mergeread.settled(read)]
    return found[-1] if found else None
