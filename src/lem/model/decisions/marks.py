"""The marks that a word of the owner's sets on a task, as `lem decisions log --by owner` writes
it: careful until its merge (his "make it careful", `Task.owner_careful`), which gives the change
the project's full review, and that he reviews the task before its merge (`/lem hold-merge`,
`Task.owner_review`), which makes the merge his.

An agent writes a mark on his word, and the record keeps no proof of that word: a typed prompt
is not kept. That is acceptable in one direction only, and each mark is in it: more review, or
his merge, the safe side. So nothing clears a mark: no command, no flag, no decision; the merge
ends the task.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.records.decisions import Taken

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.record import Record
    from lem.records.task import Task

CAREFUL = "whether the task is careful"
REVIEW = "who merges the task"
REVIEWER = "the owner"
YOURS = "{slug}: you merge it. Its review and its checks stay as they are."
ON_ITS_WAY = (
    "{slug}: your word is on record, but a merge call is already on its way to GitHub, or in "
    "its merge queue, and Lem does not take it back: lem land next {slug} says how it ended."
)


def marked(record: Record, taken: Taken, now: datetime) -> Record:
    """The record with the mark that the decision `taken` of the owner's sets, if any: careful
    until its merge, its first moment kept, or that he reviews the task before its merge, its
    newest moment, so that a word said after his approval of the merge holds that approval
    (`merge_approval.stands`)."""
    task = record.task
    if taken.by != "owner":
        return record
    if taken.what == CAREFUL and taken.chose.startswith("careful"):
        task = replace(task, owner_careful=task.owner_careful or now)
    elif taken.what == REVIEW and taken.chose == REVIEWER:
        task = replace(task, owner_review=now)
    return replace(record, task=task)


def reviews(task: Task) -> int:
    """The number of the owner's words on record that he reviews the task before its merge
    ("who merges the task": "the owner", by the owner), Lem's own mark of a task that runs
    without him among them: one more is a word after any moment, also in the same second."""
    return sum(
        1
        for decision in task.decisions
        if isinstance(decision, Taken)
        and (decision.by, decision.what, decision.chose) == ("owner", REVIEW, REVIEWER)
    )


def said(record: Record, taken: Taken) -> str | None:
    """The line for the owner after his word that he reviews the task is saved in `record`:
    the merge is his, or, while a merge call is on record (its intent, or GitHub's queue that
    took it), that the call goes on and how he learns its end. None for any other decision."""
    if (taken.by, taken.what, taken.chose) != ("owner", REVIEW, REVIEWER):
        return None
    landing = record.landing
    calling = landing is not None and (
        landing.intent is not None or landing.accepted is not None
    )
    line = ON_ITS_WAY if calling else YOURS
    return line.format(slug=record.task.slug)
