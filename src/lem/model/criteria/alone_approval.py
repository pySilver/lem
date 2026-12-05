"""An approval of a task's criteria without the owner in a task of the day that goes alone
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 2 and task 2).

Such a task takes the night's path to its criteria: the personas read them, the ladder settles
each criterion they flag, and `--alone` approves them, on either track. Nothing refuses it because
he wrote the request himself or because he said No to the criteria or changed them before. What
still refuses: a task that does not go alone now; the criteria of a request somebody else wrote
while they wait for his yes under "busy" (criterion 7: only his own "go alone" on that task lets
them go); an approval on record with no wait after it, since nothing waits then, unless the fast
track approved without him grew into a full change (`grew`, `stages/new.md`, "The fast track",
step 3), which takes that track's approval as a night's task does; and criteria
that the newest ended read of the personas did not read, by the read's digest
(`PersonaRead.digest`, as `clear.clear` checks it for `--read`; decision 3 of the task). The fast
track's approval in his name (`--small`) is refused in such a task, so the word reaches the one
route that approves in his name.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import digest, waits
from lem.model.task import merge_mark

if TYPE_CHECKING:
    from datetime import datetime

    from lem.model.criteria.read import Sheet
    from lem.model.owner.alone import Alone
    from lem.records.approvals import Approval, PersonaRead
    from lem.records.busy import Busy
    from lem.records.record import Record
    from lem.records.task import Task

READ = (
    "the personas read the criteria first and the read is recorded with lem criteria read "
    "{0} done (stages/interview.md, step 5); then lem criteria approve {0} --file FILE --alone"
)


def grew(kept: Approval, sheet: Sheet) -> bool:
    """Whether a fast-track task approved without him grew into a full change, which needs that
    track's approval: in a night's task, or in a task of the day that goes alone."""
    return kept.by == "alone" and kept.size == "small" and sheet.size == "full"


def in_his_name(task: Task) -> Refusal:
    """The refusal of `--small` in a task of the day that goes alone."""
    return Refusal(
        "goes-alone",
        f"{task.slug} goes alone, and Lem approves no criterion in the owner's name while "
        "he is away",
        READ.format(task.slug),
    )


def newest_read(task: Task) -> PersonaRead | None:
    """The newest read of the personas that ended with a result, or None."""
    ended = [
        read
        for read in task.criteria.reads
        if read.ended is not None and read.digest is not None
    ]
    return ended[-1] if ended else None


def unread(task: Task, sheet: Sheet) -> Refusal | None:
    """The refusal of criteria that the newest ended read did not read, or None."""
    marked = digest.of_texts(sheet.size, sheet.criteria)
    read = newest_read(task)
    if read is not None and read.digest == marked:
        return None
    of = "there is none" if read is None else f"it read {read.digest}"
    return Refusal(
        "not-read",
        f"{task.slug} goes alone, and --alone approves only the criteria the newest read of "
        f"the personas read: {of}, not {marked}",
        READ.format(task.slug),
    )


def not_alone(task: Task, other: str | None) -> Refusal:
    """The refusal of an approval without him (`--alone`, or Lem's in his name for a request
    that is not his) in a task of the day that does not go alone now."""
    if other:
        return Refusal(
            "not-his",
            f"{task.slug} is not the owner's own request ({other}), so its criteria wait for "
            "the owner's yes in a task of the day",
            f"show them to him before a builder starts; on his yes, lem criteria approve "
            f"{task.slug} --file FILE keeps them as his",
        )
    return Refusal(
        "with-owner",
        f"{task.slug} is a task of the day that does not go alone: his yes approves its "
        "criteria",
        f'--alone is for a night\'s task, or one the owner sent alone ("go alone", lem task '
        f"alone {task.slug})",
    )


def of_the_day(
    task: Task, sheet: Sheet, other: str | None, rule: Alone
) -> Refusal | None:
    """Why the criteria of a task of the day may not be approved without the owner now, by the
    rule `rule` (`model/owner/alone.py`), or None."""
    if not rule.alone:
        return not_alone(task, other)
    if rule.criteria_his:
        return Refusal(
            "not-his",
            f"the owner is busy, and somebody else wrote the request of {task.slug}: its "
            "criteria wait for his yes until his own go alone on this task",
            f"show them to him; on his yes, lem criteria approve {task.slug} --file FILE "
            "keeps them as his",
        )
    approvals = task.criteria.approvals
    kept = approvals[-1] if approvals else None
    if kept is not None and waits.hold_of(task) is None and not grew(kept, sheet):
        return Refusal(
            "approved",
            f"{task.slug} has approval {kept.number} of its criteria already (by {kept.by}), "
            "and nothing waits for an approval",
            "a criterion changes through its record: lem decisions criterion SLUG ...",
        )
    return unread(task, sheet)


def asked_of_him(task: Task, rule: Alone) -> Refusal | None:
    """The refusal of the criteria's ask to the owner in a task of the day that goes alone now
    and whose criteria wait for no yes of his, or None."""
    if task.night is not None or not rule.alone or rule.criteria_his:
        return None
    return Refusal(
        "goes-alone",
        f"{task.slug} goes alone: its criteria wait for no yes of the owner's, and Lem asks "
        "him nothing",
        READ.format(task.slug),
    )


def marked(record: Record, busy: Busy | None, now: datetime) -> Record:
    """The record after an approval without the owner, with his merge mark when the task goes
    alone now by his word on it or his "busy" `busy` and has none (decision 4 of the plan)."""
    return merge_mark.acted(record, busy, now)
