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
HOW = ", and say under `## How it holds the load` how the plan holds it"
PLACE = (
    "move `## The load` to the end, after the criteria and the last `## How it works`, and "
    "remove any second one"
)


def said(load: str | None) -> bool:
    """Whether the part gives a load, or no load with its reason."""
    return bool(load) and BARE.match(load or "") is None


def approved(task: Task) -> str | None:
    """The load of the task's newest approval: the one the owner approved, or None."""
    approvals = task.criteria.approvals
    return approvals[-1].load if approvals else None


def numbers(load: str | None) -> bool:
    """Whether an approved load gives numbers: a load, and not `No load: REASON`."""
    return said(load) and not (load or "").lower().startswith("no load")


def fix_of(task: Task, repair: str) -> str:
    """The way on, `repair` of the file itself, or, while the criteria wait for his yes to a
    text a change put to him, `repair` in a new file through a change from his note."""
    question = waits.question_of(task)
    if question is not None and question.digest is not None:
        return (
            f"the criteria wait for his yes to the text a change showed him: {repair} in a "
            f"new file and put it to him with lem criteria change {task.slug} --file FILE "
            '--words "HIS NOTE" (stages/interview.md, step 6)'
        )
    return f"{repair} (stages/interview.md, step 4)"


def copied(record: Record, sheet: Sheet, name: str) -> Refusal | None:
    """A plan with a load part, in a task of this release on the standard track, is refused:
    the load is the approval's, and the plan says only how it holds it."""
    found = sheet.load.text is not None or sheet.load.wrong is not None
    ours = found and sheet.size == "full"
    if not ours or not newer(record.release, BEFORE):
        return None
    slug = record.task.slug
    how = HOW if numbers(approved(record.task)) else ""
    return Refusal(
        "plan-load",
        f"{name} has a `## The load` part, and the load is kept in the owner's approval",
        f"take the part out: lem criteria approved {slug} gives the load{how}",
    )


def missing(record: Record, sheet: Sheet) -> Refusal | None:
    """The refusal of a load part in the wrong place, or of the criteria of an interview of
    this release with no load part; or None."""
    task = record.task
    if sheet.load.wrong is not None:
        return Refusal("load-place", sheet.load.wrong, fix_of(task, PLACE))
    ours = newer(record.release, BEFORE)
    checked = ours and sheet.size == "full" and interviewed(task)
    if not checked or said(sheet.load.text):
        return None
    return Refusal(
        "no-load",
        f"{task.slug} had an interview, and its criteria have no `## The load` part with "
        "a load or the reason for none",
        fix_of(task, f"end the criteria with {PART}"),
    )
