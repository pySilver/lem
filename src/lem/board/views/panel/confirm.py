"""What the step of a card shares with the step that says why there is nothing to read now
(`board_task.not_now` and `act_back` on `main`): the way back to the task."""

from typing import TYPE_CHECKING

from lem.board.inputs.names import task_href
from lem.board.inputs.parts import Link
from lem.board.inputs.task.steps import NotNow

if TYPE_CHECKING:
    from lem.board.views.world import World


def back(world: World, slug: str, label: str = "Back") -> Link:
    """The way back to the task's Overview, in its panel."""
    href = task_href(world.viewer.base, slug, under=world.viewer.view)
    return Link(href=href, label=label, frame=True)


def not_now(world: World, slug: str, said: str, *, card: str = "confirm") -> NotNow:
    """A step with nothing to read now: what it says, and the way back to the task."""
    link = back(world, slug, "Back to the task")
    return NotNow(id=card, said=said, back=link)
