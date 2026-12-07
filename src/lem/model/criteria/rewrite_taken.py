"""When a persona's rewrite of a criterion is taken, and the task with it on record (`lem criteria
rewrite`; criterion 5 of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`).

A rewrite is taken while the criteria wait for the owner's first yes after the personas' read of
this text: no approval is on record, the criteria wait for his yes, and the newest read that
ended read them, before any change of his and with only rewrites taken since. From an approval on,
a criterion changes through its record (`lem decisions criterion`). The record keeps the rewrite;
the mark of the file that the wait's question shows, when it has one, moves to the rewritten
text, so that his yes to it is not refused as a text that moved under his page.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.criteria import digest, rewrites, waits
from lem.model.criteria.read import sheet_of
from lem.model.criteria.rewrite import NAME
from lem.records.approvals import Rewrite

if TYPE_CHECKING:
    from datetime import datetime

    from lem.model.criteria.rewrite import Asked
    from lem.records.criterion import Criterion
    from lem.records.task import Task

AFTER_READ = (
    "a persona's rewrite is taken while the criteria wait for the owner's first yes after the "
    "personas' read of this text (stages/interview.md, step 6)"
)


def stopped(task: Task, asked: Asked) -> Rewrite | None:
    """The newest binding rewrite of the criterion (`rewrites.binding`) when it is the one
    `asked` names, its sentence before and after: a run again of it, which ends one that
    stopped between its record and its file. After his change or a change of the build none
    binds, so the same command is a new rewrite, which the read must allow."""
    found = [one for one in rewrites.binding(task) if one.number == asked.number]
    if not found:
        return None
    newest = found[-1]
    same_was = digest.same(newest.was, asked.was)
    return newest if same_was and digest.same(newest.now, asked.now) else None


def unshown(task: Task, criteria: tuple[Criterion, ...]) -> Rewrite | None:
    """The newest binding rewrite of a criterion whose sentence in `criteria` is not the
    rewrite's, or None: a rewrite that stopped between its record and its file."""
    newest: dict[int, Rewrite] = {one.number: one for one in rewrites.binding(task)}
    texts = {criterion.number: criterion.text for criterion in criteria}
    for number, rewrite in sorted(newest.items()):
        if not digest.same(texts.get(number, ""), rewrite.now):
            return rewrite
    return None


def approved(task: Task) -> Refusal | None:
    """The refusal of a rewrite once the criteria have an approval, or None."""
    approvals = task.criteria.approvals
    if not approvals:
        return None
    kept = approvals[-1]
    return Refusal(
        "approved",
        f"{task.slug} has approval {kept.number} of its criteria (by {kept.by})",
        f"a criterion changes through its record: lem decisions criterion {task.slug} "
        "--changed N --was TEXT --now TEXT",
    )


def unread(task: Task, text: str) -> Refusal | None:
    """The refusal of a rewrite of the criteria `text` that wait for no yes of his, or that
    the newest read did not read; None when the rewrite may be taken."""
    if waits.hold_of(task) is None:
        return Refusal(
            "not-waiting",
            f"the criteria of {task.slug} do not wait for the owner's yes",
            AFTER_READ,
        )
    ended = [one for one in task.criteria.reads if one.ended is not None]
    read = ended[-1] if ended else None
    fresh = read is not None and read.changes >= len(task.criteria.changed)
    sheet = sheet_of(text, NAME)
    if fresh and read and rewrites.read_of(read, task, sheet.size, sheet.criteria):
        return None
    return Refusal(
        "not-read",
        f"the newest read of the personas did not read the criteria of {task.slug} as they "
        "stand",
        AFTER_READ,
    )


def taken(task: Task, asked: Asked, now: datetime, sides: tuple[str, str]) -> Task:
    """The task with the rewrite `asked` on record, taken at `now`; `sides` holds the text of
    the file before and after it, and the wait's question that showed the first shows the
    second."""
    rewrite = Rewrite(
        number=asked.number,
        was=" ".join(asked.was.split()),
        now=" ".join(asked.now.split()),
        by=asked.by,
        at=now,
    )
    kept = replace(task.criteria, rewrites=(*task.criteria.rewrites, rewrite))
    before, after = (digest.shown(side.encode()) for side in sides)
    return moved(replace(task, criteria=kept), (before, after))


def moved(task: Task, shown: tuple[str, str]) -> Task:
    """The task whose wait's question shows the second mark of `shown` when it showed the
    first; as it is otherwise."""
    question = waits.question_of(task)
    if question is None or question.digest != shown[0]:
        return task
    after = replace(question, digest=shown[1])
    return replace(
        task,
        questions=tuple(
            after if one.id == question.id else one for one in task.questions
        ),
    )
