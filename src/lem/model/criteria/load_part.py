"""The load part of the criteria of an interview: the numbers the change must hold, or
`No load: REASON` (`stages/interview.md`, steps 2 and 4).

The owner's yes, or an approval without him, of the criteria of a task on the standard track that
had an interview is refused while they have no such part. The fast track and a complete request
are not checked, nor a task of the release before (`release.BEFORE`), whose interview asked no
load.
"""

import re
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.kernel.release import newer
from lem.model.landing.propose_doubts import interviewed
from lem.model.task.release import BEFORE

if TYPE_CHECKING:
    from lem.model.criteria.read import Sheet
    from lem.records.record import Record

# `No load` with no reason after it says nothing.
BARE = re.compile(r"^no load\W*$", re.IGNORECASE)
FIX = (
    "end the criteria with `## The load`: how many, how fast it grows and what must still "
    "hold at that size, in the owner's numbers, or `No load: REASON` "
    "(stages/interview.md, step 4)"
)


def said(load: str | None) -> bool:
    """Whether the part gives a load, or no load with its reason."""
    return load is not None and BARE.match(load) is None


def missing(record: Record, sheet: Sheet) -> Refusal | None:
    """The refusal of the criteria of an interview of this release with no load part, or
    None."""
    task = record.task
    checked = sheet.size == "full" and interviewed(task)
    if not checked or not newer(record.release, BEFORE) or said(sheet.load):
        return None
    return Refusal(
        "no-load",
        f"{task.slug} had an interview, and its criteria have no `## The load` part with "
        "a load or the reason for none",
        FIX,
    )
