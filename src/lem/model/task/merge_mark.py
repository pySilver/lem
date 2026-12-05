"""The owner's merge mark where a task goes alone: the decision of `/lem i-review` ("who merges the
task": "the owner", by the owner, `model/decisions/marks.py`), written in the same record write as
the act that takes the task alone (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`,
decision 4): his "go alone", his "busy" on every task, the open of a task while he is busy.

The mark is written only when the task has none: no word and no "busy" moves the moment of a mark
already there, which a merge approval of his checks (`merge_approval.stands`). Nothing clears it,
so a task that went alone at any time stays his to merge (criterion 3).
"""

from typing import TYPE_CHECKING

from lem.model.decisions import log, marks
from lem.model.owner import alone

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.busy import Busy
    from lem.records.record import Record

STAMP = "%Y-%m-%d %H:%M UTC"
# The why of the mark that his "go alone" writes, and the start of the one that his "busy"
# writes.
GO_ALONE = "go alone"
BUSY_SINCE = "busy since "


def busy_why(at: datetime) -> str:
    """The why of the mark that his "busy" said at `at` writes."""
    stamp = at.strftime(STAMP)
    return f"{BUSY_SINCE}{stamp}"


def went_alone(why: str) -> bool:
    """Whether a mark's why `why` is one that a going alone wrote: his "go alone", or his
    "busy"."""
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


def acted(record: Record, busy: Busy | None, now: datetime) -> Record:
    """The record with the owner's merge mark when the task goes alone now by his word on it
    or by his "busy" `busy`, and has none; as it is otherwise, a night's task too."""
    rule = alone.alone(record.task, busy)
    if rule.by == "word":
        return marked(record, GO_ALONE, now)
    if rule.by == "busy" and busy is not None:
        return marked(record, busy_why(busy.at), now)
    return record
