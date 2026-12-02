"""The load part of the criteria of an interview: the numbers the change must hold, or
`No load: REASON` (`stages/interview.md`, steps 2 and 4), and where it is kept.

His yes, or an approval without him, keeps the load in the approval (`Approval.load`), and every
later reader takes it from the newest approval: `lem criteria approved` and `show`, the
review's brief, the merge agent's facts, a part of a feature. A load part in the wrong place is
refused at any such approval. Criteria of a task on the standard track that had an interview are
refused with no load part, or with a bare `No load`; the fast track and a complete request are
not checked. Only a task begun after `release.BEFORE` is checked, so that a task of the release
before, whose interview asked no load, is never refused.
"""

import re
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.kernel.release import newer
from lem.model.criteria import waits
from lem.model.landing.propose_doubts import interviewed
from lem.model.task.release import BEFORE

if TYPE_CHECKING:
    from lem.model.criteria.read import Sheet
    from lem.records.record import Record
    from lem.records.task import Task

# `No load` with no reason after it says nothing.
BARE = re.compile(r"^no load\W*$", re.IGNORECASE)
PART = (
    "`## The load` after the criteria and after `## How it works`: how many, how fast it "
    "grows and what must still hold at that size, in the owner's numbers, or "
    "`No load: REASON`"
)


def said(load: str | None) -> bool:
    """Whether the part gives a load, or no load with its reason."""
    return bool(load) and BARE.match(load or "") is None


def approved(task: Task) -> str | None:
    """The load of the task's newest approval: the one the owner approved, or None."""
    approvals = task.criteria.approvals
    return approvals[-1].load if approvals else None


def fix_of(task: Task) -> str:
    """The way on: the file itself, or, while the criteria wait for his yes to a text a
    change put to him, a change from his note."""
    question = waits.question_of(task)
    if question is not None and question.digest is not None:
        return (
            f"the criteria wait for his yes to the text a change showed him: write {PART} "
            f"into a new file and put it to him with lem criteria change {task.slug} --file "
            'FILE --words "HIS NOTE" (stages/interview.md, step 6)'
        )
    return f"end the criteria with {PART} (stages/interview.md, step 4)"


def missing(record: Record, sheet: Sheet) -> Refusal | None:
    """The refusal of a load part in the wrong place, or of the criteria of an interview of
    this release with no load part; or None."""
    task = record.task
    if sheet.load.wrong is not None:
        return Refusal("load-place", sheet.load.wrong, fix_of(task))
    ours = newer(record.release, BEFORE)
    checked = ours and sheet.size == "full" and interviewed(task)
    if not checked or said(sheet.load.text):
        return None
    return Refusal(
        "no-load",
        f"{task.slug} had an interview, and its criteria have no `## The load` part with "
        "a load or the reason for none",
        fix_of(task),
    )
