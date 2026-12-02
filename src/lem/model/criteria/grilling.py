"""The grilling of the criteria on a task's record: its start, each agent's end or failure, the
agent that stands in for one that failed, and the cut at the bound (`stages/interview.md`, step
5; `lem criteria grill`).

The owner's page waits for the grilling as it waits for the personas' read, and for BOUND at
most: then `lem criteria grill SLUG wait` writes the cut, and the page goes out with what is
there and says which agent did not end. A grilling with no agent open, or with its cut written,
holds nothing.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from datetime import datetime

    from lem.model.criteria.grill_form import Found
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


def begun(task: Task, grilling: Grilling) -> Task:
    """The task with `grilling` as its newest, in place of one before; refused while one
    still holds his page."""
    if holds(task):
        raise Refusal(
            "grilling-open",
            f"a grilling of {task.slug}'s criteria runs, and his page waits for it",
            f"lem criteria grill {task.slug} wait gives it when it ends or at its bound",
        )
    return replace(task, criteria=replace(task.criteria, grilling=grilling))


def grill_of(task: Task, name: str) -> tuple[Grilling, Grill]:
    """The newest grilling of the task and its agent `name` that is still open; refused when
    there is no such agent."""
    grilling = task.criteria.grilling
    grills = grilling.grills if grilling else ()
    grill = next((one for one in grills if one.name == name), None)
    if grilling is None or grill is None or not is_open(grill):
        raise Refusal(
            "grill-seat",
            f"{name!r} is no agent of {task.slug}'s grilling that is still open",
            f"lem criteria grilled {task.slug} names each agent and what came of it",
        )
    return grilling, grill


def closed(task: Task, grill: Grill, closing: tuple[Grill, ...]) -> Task:
    """The task with `grill` replaced by the grills `closing`: its end, and a stand-in."""
    grilling, _ = grill_of(task, grill.name)
    grills: list[Grill] = []
    for one in grilling.grills:
        grills.extend(closing if one.name == grill.name else (one,))
    kept = replace(grilling, grills=tuple(grills))
    return replace(task, criteria=replace(task.criteria, grilling=kept))


def ended(task: Task, name: str, found: Found, now: datetime) -> tuple[Task, Grill]:
    """The task with the agent `name`'s obstacles and view, and that agent; an end after
    the cut is kept too, for the lead and the pull request."""
    _, grill = grill_of(task, name)
    done = replace(grill, ended=now, obstacles=found.obstacles, view=found.view)
    return closed(task, grill, (done,)), done


def cut(task: Task, now: datetime) -> Task:
    """The task with its grilling cut at `now`, once the bound has passed and an agent is
    still open; otherwise as it is."""
    grilling = task.criteria.grilling
    if grilling is None or not holds(task):
        return task
    if now < grilling.started + BOUND:
        return task
    kept = replace(grilling, cut=now)
    return replace(task, criteria=replace(task.criteria, grilling=kept))
