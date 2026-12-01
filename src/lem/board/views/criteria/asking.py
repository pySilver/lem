"""The criteria's wait on the tab: whether it is the fast track's one criterion, and what the
owner's answer on record says until the task's session takes it."""

from typing import TYPE_CHECKING

from lem.board.inputs.clock import stamp

if TYPE_CHECKING:
    from lem.board.views.world import World
    from lem.records.questions import Question
    from lem.records.task import Task

WAITING = "criteria.md"
ON_RECORD = "Your answer is on record: the task’s session takes it."


def fast(task: Task) -> bool:
    """Whether the criteria are the fast track's one criterion of a request someone else
    wrote."""
    shape = task.shape
    return shape is not None and shape.track == "small" and shape.someone_else


def took_of(world: World, question: Question) -> str | None:
    """What the owner's answer on record says, or None with no answer."""
    answer = question.answer
    if answer is None:
        return None
    where = ""
    if answer.device:
        where = f", from the {answer.device}"
    elif answer.source == "session":
        where = ", in the task’s session"
    when = stamp(answer.at, world.clock.now, world.clock.zone)
    label = answer.label or answer.option
    return f"{ON_RECORD} You picked {label} on “{question.question}” at {when}{where}."
