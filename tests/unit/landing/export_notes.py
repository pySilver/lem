"""The case of `docs/plans/2026-12-07-merge-question-gives-the-verdict-reason.md`: the open pull
request of export-notes, proposed not green because the review does not cover the change."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from unit.landing.merges import opened
from unit.landing.worlds import OPENED

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead
    from lem.records.record import Record

SLUG = "export-notes"
COVER = "the review does not cover this change: nobody reviewed what changed after it"


def export_notes(*reads: MergeRead, reasons: tuple[str, ...] = (COVER,)) -> Record:
    """The open pull request of export-notes, proposed not green for `reasons`, with `reads`."""
    proposed = replace(OPENED["proposed"], green=not reasons, reasons=reasons)
    record = opened(reads=reads, proposed=proposed)
    return replace(record, task=replace(record.task, slug=SLUG))
