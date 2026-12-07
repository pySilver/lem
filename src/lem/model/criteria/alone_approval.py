"""An approval of a task's criteria without the owner in a task that runs without him off the
night's path: one the key `--auto` opened, or one that went alone by his word on Lem 0.4.26
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 2 and task 2;
`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 5, questions 2 and 6 of
its plan talk). A night's task keeps its own rule (`approvers.by_night`).

Such a task takes the night's path to its criteria: the personas read them on either track and
never skip, the ladder settles each criterion they flag, and `--alone` approves them. Nothing
refuses it because he wrote the request himself or because he said No to the criteria or changed
them before. What still refuses: a task that runs with the owner; an approval on record with no
wait after it, since nothing waits then, unless the fast track approved without him grew into a
full change (`grown`, `approvers.grew`; `stages/new.md`, "The fast track", step 3), which takes
that track's approval as in a night's task; and criteria that the newest ended read of the
personas did not read, by the read's digest (`PersonaRead.digest`, as `clear.clear` checks it for
`--read`; decision 3 of the task). The fast track's approval in his name (`--small`) is refused in
such a task, since he is away from it (`in_his_name`).
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import digest, rewrites, waits
from lem.model.owner import alone

if TYPE_CHECKING:
    from lem.model.criteria.read import Sheet
    from lem.records.approvals import PersonaRead
    from lem.records.task import Task

READ = (
    "the personas read the criteria first and the read is recorded with lem criteria read "
    "{0} done (stages/interview.md, step 5); then lem criteria approve {0} --file FILE --alone"
)


def in_his_name(task: Task) -> Refusal:
    """The refusal of `--small` in a task that runs without the owner off the night's path."""
    return Refusal(
        "goes-alone",
        f"{task.slug} runs without the owner, and Lem approves no criterion in the owner's "
        "name while he is away",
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
    """The refusal of criteria that the newest ended read did not read, or None; a persona's
    rewrite taken since the read is read (`rewrites.py`)."""
    marked = digest.of_texts(sheet.size, sheet.criteria)
    read = newest_read(task)
    if read is not None and rewrites.read_of(read, task, sheet.size, sheet.criteria):
        return None
    of = "there is none" if read is None else f"it read {read.digest}"
    return Refusal(
        "not-read",
        f"{task.slug} runs without the owner, and --alone approves only the criteria the "
        f"newest read of the personas read: {of}, not {marked}",
        READ.format(task.slug),
    )


def not_alone(task: Task, other: str | None) -> Refusal:
    """The refusal of an approval without him (`--alone`, or Lem's in his name for a request
    that is not his) in a task that runs with the owner."""
    if other:
        return Refusal(
            "not-his",
            f"{task.slug} is not the owner's own request ({other}), so its criteria wait for "
            "the owner's yes in a task that runs with him",
            f"show them to him before a builder starts; on his yes, lem criteria approve "
            f"{task.slug} --file FILE keeps them as his",
        )
    return Refusal(
        "with-owner",
        f"{task.slug} runs with the owner, and only his yes approves its criteria: a task's "
        "way is chosen once, at its open",
        f"show them to him and, on his yes, run lem criteria approve {task.slug} --file FILE; "
        "--alone is only for a night's task or one opened with the key: /lem new WORDS --auto",
    )


def of_the_day(
    task: Task, sheet: Sheet, other: str | None, rule: alone.Alone, *, grown: bool
) -> Refusal | None:
    """Why the criteria of a task off the night's path may not be approved without the owner
    now, by the rule `rule` (`model/owner/alone.py`), or None; `grown` when the fast track it
    was approved on without him grew into a full change, whose approval waits for nothing."""
    if not rule.alone:
        return not_alone(task, other)
    approvals = task.criteria.approvals
    if approvals and not grown and waits.hold_of(task) is None:
        kept = approvals[-1]
        return Refusal(
            "approved",
            f"{task.slug} has approval {kept.number} of its criteria already (by {kept.by}), "
            "and nothing waits for an approval",
            "a criterion changes through its record: lem decisions criterion SLUG ...",
        )
    return unread(task, sheet)


def asked_of_him(task: Task, rule: alone.Alone) -> Refusal | None:
    """The refusal of the criteria's ask to the owner in a task that runs without him off the
    night's path, or None."""
    if alone.night_path(task) or not rule.alone:
        return None
    return Refusal(
        "goes-alone",
        f"{task.slug} runs without the owner: its criteria wait for no yes of the owner's, "
        "and Lem asks him nothing",
        READ.format(task.slug),
    )
