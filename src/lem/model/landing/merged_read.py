"""Each read's own review file, and the read a merge followed (the list of what merged).

`merge-review.md` holds the newest read's text, which a later read of the same tip replaces;
the list of what merged shows the review the merge followed, so each read also keeps its text
in a file of its own, named in the read (`MergeRead.review`). The read a merge followed is the
newest `merge` verdict of the merged head on the base the merge record names as read
(`Merged.base_read`), and of any base when the record names none.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead

# A read's review by the first twelve characters of its tip and base, the landing's round, its
# dispatch, and its place among the reads of that dispatch (a fresh agent answers a dispatch
# again after an answer that could not be recorded).
REVIEW = "merge-review-{0:.12}-{1:.12}-{2}-{3}-{4}.md"


def reviewed(landing: Landing | None, read: MergeRead) -> MergeRead:
    """`read`, the next read of `landing`, with the path of its own review file."""
    found = landing or Landing()
    dispatches = [earlier.dispatch for earlier in found.reads]
    place = dispatches.count(read.dispatch) + 1
    named = (read.tip, read.base, found.round, read.dispatch or 0, place)
    return replace(read, review=REVIEW.format(*named))


def followed(landing: Landing) -> MergeRead | None:
    """The read the merge followed, or None for a landing with no merge or no such read."""
    merged = landing.merged
    if merged is None:
        return None
    found = [
        read
        for read in landing.reads
        if read.tip == merged.merged_head and read.verdict == "merge"
    ]
    named = [read for read in found if read.base == merged.base_read]
    chosen = named or found
    return chosen[-1] if chosen else None
