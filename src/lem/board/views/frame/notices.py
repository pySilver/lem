"""The notices at the top of the sidebar: demo data, and each blocked task with its line.
The review's stop appears among the questions that wait for the owner (`waits/kinds.py`)."""

from typing import TYPE_CHECKING

from lem.board.inputs.names import task_href, title_of
from lem.board.inputs.sidebar import Notice
from lem.board.views import telling, words
from lem.model.landing import review_stop
from lem.records.holds import Blocked, ReleaseHold

if TYPE_CHECKING:
    from lem.board.views.frame.counted import Counted
    from lem.board.views.world import Seen, World

ALERT = "triangle-exclamation"
DEMO = "These tasks are examples and not real work. Nothing on this page waits for you."
DEMO_NOTICE = Notice(
    id="notice-demo", kind="demo", icon=ALERT, head="Demo data.", said=DEMO
)


def notices(world: World, counts: Counted) -> tuple[Notice, ...]:
    """Every notice of the page, in its order."""
    demo = DEMO_NOTICE if world.demo else None
    held = filter(stopped, (pair[0] for pair in counts.placed))
    first = () if demo is None else (demo,)
    return first + tuple(blocked(world, seen) for seen in held)


def stopped(seen: Seen) -> bool:
    """Whether a task that did not end is blocked, or began two releases back; a task the
    review's stop holds waits for the owner's answer, and is not blocked."""
    task = seen.record.task
    ended = task.status in {"landed", "answered", "dropped"}
    held = isinstance(task.hold, Blocked | ReleaseHold)
    return not ended and held and review_stop.waiting(task) is None


def blocked(world: World, seen: Seen) -> Notice:
    """The notice of a blocked task, with its line."""
    task = seen.record.task
    hold = task.hold
    line = hold.say if isinstance(hold, ReleaseHold) else telling.said(seen.record)
    said = words.capital(line) if line else "No line is on record."
    return Notice(
        id=f"notice-blocked-{task.slug}",
        kind="blocked",
        look="bad",
        icon=ALERT,
        head="Blocked:",
        said=said,
        task=task_href(world.viewer.base, task.slug),
        task_title=title_of(task.slug),
    )
