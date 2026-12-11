"""A task that runs without the owner (`model/owner/way.py`), queued after a task that was
dropped: its session decides it from the project's settings and notes, and asks him nothing
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, criterion 2). Its start is
refused with the session's decision, once no task it waits for still runs (`behind.behind`), and
its read again lifts the dropped task, which for a task with the owner only his word does
(`read.removal_refusal`).
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.owner import way

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.records.task import Task

DROPPED = "dropped"
QUEUED = "queued"
# The code of the refusal of such a task's start.
DECIDE = "after-dropped-decide"


def decided(task: Task, which: str) -> Refusal | None:
    """The refusal of the start of `task`, queued after the dropped tasks `which`: its session
    decides, and logs what it took. None once its read again took it out of the queue, since
    that read was the decision: a feature keeps its dropped part in `after`."""
    if task.status != QUEUED:
        return None
    slug = task.slug
    return Refusal(
        DECIDE,
        f"{slug} runs without the owner and is queued after {which}: its session decides "
        "from the project's settings and notes, and Lem asks him nothing until its pull "
        "request",
        f'log the decision first: lem decisions log {slug} --by lem --what "the dropped '
        'task before it" --chose CHOICE --why "WHY"; then, when its work no longer needs '
        f"that result, lem task read {slug} again with no --after for it, and when it still "
        "needs it, drop it as /lem drop does (stages/correct.md, drop)",
    )


def his_word_lifts(
    task: Task, removed: tuple[str, ...], others: Mapping[str, str]
) -> tuple[str, ...]:
    """The tasks of `removed` that only the owner's word takes out of the queue of `task`, or
    out of a feature's wait for its parts (`read.parts_of`): each of them, but a dropped one in
    a task that runs without him."""
    if not way.autonomous(task):
        return removed
    return tuple(one for one in removed if others.get(one) != DROPPED)
