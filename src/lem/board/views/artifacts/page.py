"""The page the tab Artifacts opens on (criteria 1, 2, 4 and 5 of
`docs/plans/2026-12-11-artifacts-tab-rethought.md`): the merge review's verdict with its facts,
the request, the criteria, the explainer pages as cards, and the words of the link to the list of
all the task's files, drawn from the task's own files and record with no agent run.

Each part takes one of three forms: one line in its place when the task has no such file
(`No merge review yet`), the part in its parts, or the document's text whole with its file name
when the board cannot read its parts. The page reads three documents and the explainer pages'
titles whatever the count of files (`reads.py`); its count is the length of the list the tab
builds (`listing.count`, which counts the entries of `listing.entries_of` with none placed), so
that the sample task of 155 files in its folder shows `All 153 files`, the list leaving out
`task.json` and `session-acts.jsonl` (decision 9).
"""

from typing import TYPE_CHECKING

from lem.board.inputs.names import plural
from lem.board.inputs.task.artifacts import Band, Page
from lem.board.views.artifacts import agreed, band, cards, listing, request

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World

NO_REVIEW = "No merge review yet"


def page_of(world: World, seen: Seen) -> Page:
    """The page of the task `seen` (a task whose folder the page read, `previews.py`)."""
    review = band.review_of(world, seen)
    shown = cards.cards_of(world, seen)
    count = listing.count(seen)
    return Page(
        band=review if isinstance(review, Band) else None,
        review=None if review is None or isinstance(review, Band) else review,
        no_review=NO_REVIEW if review is None else None,
        request=request.request_of(world, seen),
        criteria=agreed.agreed_of(world, seen),
        pages=shown,
        no_pages=None if shown else cards.NONE_YET,
        files=f"All {plural(count, 'file')}",
        count=count,
    )
