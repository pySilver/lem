"""The case of `docs/plans/2026-12-07-merge-question-gives-the-verdict-reason.md`: the open pull
request of export-notes, proposed not green because the review does not cover the change, and the
merge agent's call on `main` moved to 924d6c075, as this release and Lem 0.4.25 record it."""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.model.landing import merge_said
from lem.model.owner.looks import MergeBasis
from lem.records.landing.propose import MergeRead
from unit.landing.merges import MOVED_TREE, opened
from unit.landing.test_verdict_why import BASE_SAYS, BRIEFED, CALL, MOVED, OLD_CALL
from unit.landing.worlds import OPENED

if TYPE_CHECKING:
    from lem.records.record import Record

SLUG = "export-notes"
REVIEW = "merge-review-export-notes.md"
COVER = "the review does not cover this change: nobody reviewed what changed after it"
# The question's last line on 924d6c075.
BASE_LINE = (
    "main moved after the checks to 924d6c075; the merge agent reads the move as safe: "
    f"{BASE_SAYS}"
)
# origin's base as last fetched: 924d6c075, and the merge agent lands nothing itself.
ON_MOVED = MergeBasis(tree=MOVED_TREE, base=MOVED, land="agent")


def export_notes(*reads: MergeRead, reasons: tuple[str, ...] = (COVER,)) -> Record:
    """The open pull request of export-notes, proposed not green for `reasons`, with `reads`."""
    proposed = replace(OPENED["proposed"], green=not reasons, reasons=reasons)
    record = opened(reads=reads, proposed=proposed)
    return replace(record, task=replace(record.task, slug=SLUG))


def called() -> MergeRead:
    """The merge agent's call of criterion 1 on 924d6c075, with its review file."""
    return replace(merge_said.answered(BRIEFED, CALL, moved=True), review=REVIEW)


def old_call() -> MergeRead:
    """The read of the same call as Lem 0.4.25 recorded it: the base sentence in `why`."""
    read = msgspec.json.decode(msgspec.json.encode(OLD_CALL), type=MergeRead)
    return replace(read, review=REVIEW)
