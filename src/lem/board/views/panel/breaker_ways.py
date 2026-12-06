"""Where the owner answers a breaker on its card (`board_task.breaker_card` on `main`): while it
waits, the Inbox's line or the session's, and the lines he types; while the task is parked, that
the breaker waits for nobody, and no line: the large card has the lines that resume and drop a
parked task."""

from typing import TYPE_CHECKING, NamedTuple

from lem.board.views.panel import inbox, lines, ways
from lem.board.views.panel.answer import answer
from lem.records.holds import BreakerHold, Parked

if TYPE_CHECKING:
    from lem.board.inputs.ways import Way
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Rows
    from lem.records.busy import Busy
    from lem.records.task import Task

PARKED = "The task is parked: this breaker waits for nobody until you bring it back."
WHERE = "help in the task’s session."


class Asks(NamedTuple):
    """Where the owner answers a breaker, and the ways beside it."""

    where: str | None = None
    ways: tuple[Way, ...] = ()


def asks(world: World, seen: Seen, rows: Rows) -> Asks:
    """Where the owner answers the breaker of the task of `seen`."""
    task = seen.record.task
    if not isinstance(task.hold, BreakerHold):
        return Asks(where=resting(task, seen.busy))
    typed = lines.owner_lines(task)
    found = ways.inbox_ways(world, seen, rows) or ways.session_ways(world, seen)
    where = where_of(world, task.slug, rows)
    return Asks(where=where, ways=(*found, *typed))


def resting(task: Task, busy: Busy | None) -> str:
    """Where a breaker that waits for nobody is answered: nowhere while the task is
    parked, else where the task says, with the owner's word `busy` on the machine."""
    return PARKED if isinstance(task.hold, Parked) else answer(task, busy=busy)


def where_of(world: World, slug: str, rows: Rows) -> str | None:
    """Where he answers: in the session; None while the Inbox's line says where."""
    said = inbox.inbox_of(world, slug, rows)
    if said is not None and said.asks:
        return None
    return WHERE
