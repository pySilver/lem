"""The personas' rewrites on record, as every reader of the criteria takes them (criterion 5 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, and decision 22 of its task):
which rewrites bind the text his page shows, and the read that stays the read of the rewritten
text.

A rewrite binds while the newest read that ended is of the text before any change of his, the
scope of `model/asks/criteria_above.py` `doubted`: the rewrites taken since that read. After his
own change of the criteria none binds, and his page shows his change; nor after a change of the
build (a `CriterionChanged` of the task's decisions), so his approval of the criteria it changed
meets no rewrite of the text before it. A text that differs from the
one a read or the grilling marked only by rewrites taken since is the text they read: a rewrite
keeps its criterion's rule, and the owner's ruling takes it as the personas' own.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.criteria import digest
from lem.records.decisions import CriterionChanged

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.approvals import Approval, PersonaRead, Rewrite, Size
    from lem.records.criterion import Criterion
    from lem.records.task import Task


def since(rewrites: tuple[Rewrite, ...], moment: datetime) -> tuple[Rewrite, ...]:
    """The rewrites of `rewrites` taken at `moment` or after it."""
    return tuple(one for one in rewrites if one.at >= moment)


def binding(task: Task) -> tuple[Rewrite, ...]:
    """The rewrites that bind the text of the task's criteria: those taken since the newest
    read that ended, while no change of his and no change of the build came after that read;
    none otherwise."""
    ended = [read for read in task.criteria.reads if read.ended is not None]
    read = ended[-1] if ended else None
    if read is None or read.ended is None:
        return ()
    if len(task.criteria.changed) > read.changes:
        return ()
    built = (one for one in task.decisions if isinstance(one, CriterionChanged))
    if any(one.at >= read.ended for one in built):
        return ()
    return since(task.criteria.rewrites, read.ended)


def undone(
    criteria: tuple[Criterion, ...], rewrites: tuple[Rewrite, ...]
) -> tuple[Criterion, ...]:
    """`criteria` with each of `rewrites` taken back, the newest first, where its criterion
    still says the rewrite's sentence."""
    found = list(criteria)
    for rewrite in reversed(rewrites):
        for index, criterion in enumerate(found):
            same = digest.same(criterion.text, rewrite.now)
            if criterion.number == rewrite.number and same:
                found[index] = replace(criterion, text=rewrite.was)
    return tuple(found)


def taken_back(
    task: Task, moment: datetime, size: Size, criteria: tuple[Criterion, ...]
) -> str | None:
    """The mark of `criteria`, of the size `size`, with the task's rewrites taken since
    `moment` taken back; None when no rewrite was taken since."""
    taken = since(task.criteria.rewrites, moment)
    if not taken:
        return None
    return digest.of_texts(size, undone(criteria, taken))


def read_of(
    read: PersonaRead, task: Task, size: Size, criteria: tuple[Criterion, ...]
) -> bool:
    """Whether `read` of the task's criteria read `criteria`, of the size `size`: they are its
    text, or its text with rewrites of the task taken since it ended."""
    if read.digest == digest.of_texts(size, criteria):
        return True
    moment = read.ended or read.started
    return read.digest is not None and read.digest == taken_back(
        task, moment, size, criteria
    )


def approval_read(read: PersonaRead, task: Task, approval: Approval) -> bool:
    """Whether `read` read the criteria `approval` approved: its mark, or its criteria with
    the task's rewrites taken since the read taken back."""
    if read.digest == approval.digest:
        return True
    moment = read.ended or read.started
    back = taken_back(task, moment, approval.size, approval.criteria)
    return read.digest is not None and read.digest == back


def grilled(
    task: Task,
    marks: tuple[str, str | None],
    size: Size,
    criteria: tuple[Criterion, ...],
) -> tuple[str, str | None]:
    """The marks `marks` of `criteria` and their load as a reader of the grilling compares
    them: the grilling's own when they differ from the text it grilled only by rewrites taken
    since."""
    found = task.criteria.grilling
    if found is None or found.load != marks[1]:
        return marks
    if found.digest == taken_back(task, found.started, size, criteria):
        return found.digest, found.load
    return marks
