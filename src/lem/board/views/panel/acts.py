"""What a task's header offers (`board_task.head_acts` on `main`): the click that goes to the
task's session (`go.go_of`), and the merge that the board server runs now. The header is the one
place of each in the panel."""

from typing import TYPE_CHECKING

from lem.board.inputs.task.head import HeadActs
from lem.board.views.panel import go

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World


def head_acts(world: World, seen: Seen) -> HeadActs | None:
    """The click to the task's session and the merge the server runs now; None with
    neither."""
    click = go.go_of(world, seen)
    merging = seen.record.task.slug in world.running
    if click is None and not merging:
        return None
    return HeadActs(go=click, merging=merging)
