"""The grilling of the criteria on a task's record: its one start, each agent's end or failure,
and the cut at the bound (`stages/interview.md`, step 5; `lem criteria grill`).

The owner's page waits for the grilling as it waits for the personas' read, and for BOUND at
most. The bound is a written fact, the cut, so that no rule of his turn reads a clock: every
writer of the grilling (`lem criteria grill SLUG wait` and `done`, `lem criteria approve`)
applies `cut` first, on the record it writes, and an answer that comes after the cut is refused.
What his page showed is what the record holds. A grilling with no agent open, or with its cut
written, holds nothing.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.grilling import Grill, Grilling
    from lem.records.task import Task

# How long the owner's page waits for a grilling agent at most: twice the longest scout of the
# 12 on record (1.8 to 4.0 minutes, median 3.3; the task records of Lem's own repository from
# 2026-11-27 to 2026-12-01), as a grilling reads the code that a scout reads and the criteria
# beside it. The personas' read took 0.8 to 2.0 minutes in 25 reads of the same records, so the
# page waited about 2 minutes after the criteria before; now it waits 8 at most.
BOUND = timedelta(minutes=8)


def is_open(grill: Grill) -> bool:
    """Whether an agent of the grilling has neither ended nor failed."""
    return grill.ended is None and grill.failed is None


def holds(task: Task) -> bool:
    """Whether the task's grilling holds the owner's page: an agent still reads, and no cut
    is written."""
    grilling = task.criteria.grilling
    if grilling is None or grilling.cut is not None:
        return False
    return any(map(is_open, grilling.grills))


def past(grilling: Grilling, now: datetime) -> bool:
    """Whether `now` is past the bound of `grilling`: the one rule of the bound."""
    return now >= grilling.started + BOUND


def cut(task: Task, now: datetime) -> Task:
    """The task with its grilling cut at `now` when it still holds and the bound has passed;
    otherwise the task itself."""
    grilling = task.criteria.grilling
    if grilling is None or not holds(task) or not past(grilling, now):
        return task
    kept = replace(grilling, cut=now)
    return replace(task, criteria=replace(task.criteria, grilling=kept))


def begun(task: Task, grilling: Grilling) -> Task:
    """The task with `grilling`; refused when the task has one already: one grilling for its
    criteria, also after a cut or a change of his."""
    if task.criteria.grilling is not None:
        raise Refusal(
            "grilling-begun",
            f"{task.slug}'s criteria were grilled already, and a grilling runs once",
            f"lem criteria grilled {task.slug} gives what it found",
        )
    return replace(task, criteria=replace(task.criteria, grilling=grilling))


def grill_of(task: Task, number: int) -> tuple[Grilling, Grill]:
    """The task's grilling and its open agent `number`; refused when there is none, and when
    the grilling is cut: an answer after the cut is not taken."""
    grilling = task.criteria.grilling
    grills = grilling.grills if grilling else ()
    grill = next((one for one in grills if one.number == number), None)
    if (
        grilling is None
        or grill is None
        or not is_open(grill)
        or grilling.cut is not None
    ):
        raise Refusal(
            "grill-seat",
            f"{task.slug}'s grilling has no agent {number} that is still open, before the cut",
            f"lem criteria grilled {task.slug} names each agent and what came of it",
        )
    return grilling, grill


def closed(task: Task, number: int, closing: tuple[Grill, ...]) -> Task:
    """The task with its agent `number` replaced by the grills `closing`: its end, and the
    agent that stands in for it."""
    grilling, _ = grill_of(task, number)
    grills: list[Grill] = []
    for one in grilling.grills:
        grills.extend(closing if one.number == number else (one,))
    kept = replace(grilling, grills=tuple(grills))
    return replace(task, criteria=replace(task.criteria, grilling=kept))
