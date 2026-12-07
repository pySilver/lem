"""The owner's merge mark where a task goes alone: the decision of `/lem i-review` ("who merges the
task": "the owner", by the owner, `model/decisions/marks.py`), written in the same record write as
the act that takes the task alone (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`,
decision 4): his "go alone" of Lem 0.4.26, and his "busy" of that release, whose marks stay. And
`lem land propose` writes it, why `autonomous`, for each task that runs without him and has none,
in the write of its push (`autonomous`): a task the key `--auto` opened and a night's task, whose
open writes none (`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 2).

The mark is written only when the task has none: no word moves the moment of a mark
already there, which a merge approval of his checks (`merge_approval.stands`). Nothing clears it,
so a task that went alone at any time stays his to merge (criterion 3).
"""

from typing import TYPE_CHECKING

from lem.model.decisions import log, marks
from lem.model.owner import alone, way

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.record import Record

STAMP = "%Y-%m-%d %H:%M UTC"
# The why of the mark that his "go alone" writes, and the start of the one that his "busy" of
# Lem 0.4.26 wrote, which a record of that release may hold; 0.4.28 or later may drop it.
GO_ALONE = "go alone"
BUSY_SINCE = "busy since "
# The why of the mark that `lem land propose` writes for a task that runs without him.
AUTONOMOUS = "autonomous"


def went_alone(why: str) -> bool:
    """Whether a mark's why `why` is one that a going alone wrote: his "go alone", or his
    "busy" of Lem 0.4.26."""
    return why == GO_ALONE or why.startswith(BUSY_SINCE)


def marked(record: Record, why: str, at: datetime) -> Record:
    """The record with the owner's merge mark, its decision's why `why`, when it has none."""
    if record.task.owner_review is not None:
        return record
    asked = log.Logged(
        what=marks.REVIEW,
        chose=marks.REVIEWER,
        why=why,
        by="owner",
    )
    return log.logged(record, asked=asked, now=at)


def autonomous(record: Record, now: datetime) -> Record:
    """The record with the owner's merge mark, why `autonomous`, when the task runs without him
    (`way.autonomous`) and has none; as it is otherwise."""
    if not way.autonomous(record.task):
        return record
    return marked(record, AUTONOMOUS, now)


def acted(record: Record, now: datetime) -> Record:
    """The record with the owner's merge mark when the task goes alone now by its way, and has
    none; as it is otherwise, a night's task too."""
    if alone.alone(record.task).by == "word":
        return marked(record, GO_ALONE, now)
    return record
