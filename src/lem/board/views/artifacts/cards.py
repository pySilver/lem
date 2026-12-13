"""The explainer pages on the Artifacts page, as cards, from the rows of `explainers_of`
(`panel/explainers.py`), each at the time its file changed, newest first. The pull request's
pages, one for each tip the merge agent read, fold to the newest one, and every other page is a
card of its own (the plan's first decision). A card opens its page over the whole board, as a
row of the Overview does.
"""

from typing import TYPE_CHECKING

from lem.board.views.panel import explainers

if TYPE_CHECKING:
    from lem.board.inputs.explainer import Explainer
    from lem.board.views.world import Seen, World

NONE_YET = "No explainer page yet"


def cards_of(world: World, seen: Seen) -> tuple[Explainer, ...]:
    """The task's explainer pages as cards, newest first, its pull request's pages folded to
    the newest."""
    rows = explainers.explainers_of(world, seen)
    merges = [row for row in rows if row.kind == explainers.MERGE]
    folded = {id(row) for row in merges[1:]}
    return tuple(row for row in rows if id(row) not in folded)
