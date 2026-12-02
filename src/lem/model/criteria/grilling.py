"""The grilling of the criteria on a task's record: its one start, and each agent's end or
failure (`stages/interview.md`, step 5; `lem criteria grill`).

The record holds facts only. The owner's page waits while an agent is open, as it waits for
the personas' read; time is the session's: `lem criteria grill SLUG wait` returns at BOUND
after the start at most, and the session closes each agent still open as failed. A closed agent
takes no second answer: what his page showed is what the record holds.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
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
    """Whether the task's grilling holds the owner's page: an agent is still open."""
    grilling = task.criteria.grilling
    return grilling is not None and any(map(is_open, grilling.grills))


def begun(task: Task, grilling: Grilling) -> Task:
    """The task with `grilling`; refused when the task has one already: one grilling for its
    criteria, also after a change of his."""
    if task.criteria.grilling is not None:
        raise Refusal(
            "grilling-begun",
            f"{task.slug}'s criteria were grilled already, and a grilling runs once",
            f"lem criteria grilled {task.slug} gives what it found",
        )
    return replace(task, criteria=replace(task.criteria, grilling=grilling))


def grill_of(task: Task, number: int) -> tuple[Grilling, Grill]:
    """The task's grilling and its open agent `number`; refused when there is none: a closed
    agent takes no second answer."""
    grilling = task.criteria.grilling
    grills = grilling.grills if grilling else ()
    grill = next((one for one in grills if one.number == number), None)
    if grilling is None or grill is None or not is_open(grill):
        raise Refusal(
            "grill-seat",
            f"{task.slug}'s grilling has no agent {number} that is still open",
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
