"""A careful task that the merge agent merged, `serve-restart-verb`, for the cases of the list
of what merged: its landing, the read the merge followed with its review file, and the moments
of its merge and of the owner's look."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from unit.landing.worlds import BASE, MERGED, MOMENT, OPENED, READ, task

if TYPE_CHECKING:
    from lem.records.record import Record

SLUG = "serve-restart-verb"
RIGHT = "The change is right; one note: no test runs restart twice."
REVIEW = "merge-review-111111111111-bbbbbbbbbbbb-1-1-1.md"
MERGED_AT = MOMENT + timedelta(hours=3)
NOW = MERGED_AT + timedelta(hours=5)


def landed(*, careful: bool = True, by: str = "merger", **landing: object) -> Record:
    """The task `serve-restart-verb`, landed by the merge of `by`, careful or not."""
    proposed = replace(OPENED["proposed"], careful=careful)
    merged = replace(MERGED, by=by, base_read=BASE, at=MERGED_AT)
    reads = (replace(READ, why=RIGHT, review=REVIEW),)
    fields = {
        **OPENED,
        "phase": "ended",
        "proposed": proposed,
        "reads": reads,
        "merged": merged,
        **landing,
    }
    made = task("landed", **fields)
    return replace(made, task=replace(made.task, slug=SLUG, since=MERGED_AT))
