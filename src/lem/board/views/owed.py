"""What waits for the owner in a workspace, as every view counts it: the rows of
`model/owner/waiting.py` from the world's look at each task, and the same rows by task.

The sidebar, the title, the phone's icon, Waits for you and a task's header all read these
rows, so that each place says the same. A page reads them once (`World.waiting`). A world for the
task frame alone holds the rows of its opened task alone, and refuses every other read of them,
so that no part shows rows of tasks whose facts it did not read.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.owner import sessions
from lem.model.owner import waiting

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Look, Row, Rows


def look_of(seen: Seen, conflicts: frozenset[str]) -> Look:
    """One task as the list reads it."""
    return replace(
        seen.merge_look(),
        session=seen.session,
        stop=seen.stop,
        worktree=seen.worktree,
        conflict=seen.record.task.slug in conflicts,
        turned=sessions.turned_of(seen.record, seen.acts),
    )


def rows(world: World) -> Rows:
    """Every row of what waits for the owner, in the list's order, as the world read them."""
    if not world.whole:
        raise ValueError("a world of one task's frame holds no other task's rows")
    return world.waiting


def counted(world: World) -> Rows:
    """The rows of each task the world holds whole, in the list's order: every task's, or the
    opened task's alone, each as a look at every task gives it."""
    conflicts = world.forge.conflicts
    tasks = {seen.record.task.slug: seen.record.task for seen in world.tasks}
    held = (seen for seen in world.tasks if whole_in(world, seen.record.task.slug))
    looks = tuple(look_of(seen, conflicts) for seen in held)
    return waiting.rows(looks, now=world.clock.now, tasks=tasks)


def whole_in(world: World, slug: str) -> bool:
    """Whether the world holds the facts of task `slug` beside its record."""
    return world.whole or slug == world.viewer.task


def stacks(world: World) -> tuple[Rows, ...]:
    """The rows by task, each in the place of its first row."""
    return waiting.stacks(rows(world))


def of_task(world: World, slug: str) -> tuple[Row, ...]:
    """The rows of one task, in the list's order."""
    if not whole_in(world, slug):
        raise ValueError(f"a world of one task's frame holds no rows of {slug}")
    return mine(world.waiting, slug)


def mine(found: Rows, slug: str) -> Rows:
    """The rows of `found` that are of the task `slug`."""
    return tuple(row for row in found if row.task == slug)


def seen(world: World, slug: str) -> Seen:
    """The task `slug` of the world."""
    return next(each for each in world.tasks if each.record.task.slug == slug)
