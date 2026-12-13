"""The tab Checks and review of a task (`board_task.checks_tab` on `main`): its overview
(`checks/glance.py`), then the card of the commands of the newest run of the checks. Both read the
run's result by the one rule of `model/landing/checks_result.py`. A task that ended with no
checks and no review says so; a pruned task says what went with its journal."""

from typing import TYPE_CHECKING

from lem.board.inputs.task.checks import Checks
from lem.board.views.checks import commands
from lem.board.views.checks.glance import glance_of
from lem.board.views.panel import pruned
from lem.model.landing import checks_result

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World

ENDED = frozenset(("landed", "answered", "dropped"))
NEITHER = "The task ended with no checks and no review on record"


def checks(world: World, seen: Seen) -> Checks:
    """The tab Checks and review of the task `seen`."""
    if pruned.summary_of(seen) is not None:
        return Checks(went=pruned.went(world, seen, "checks"))
    record = seen.record
    run = checks_result.of(record)
    landing = record.landing
    if record.task.status in ENDED and not (
        run or (landing and (landing.reviews or landing.proposed))
    ):
        return Checks(ended=NEITHER)
    return Checks(
        glance=glance_of(world, seen, run),
        commands_said=commands.said_of(run),
        commands=commands.listed(world, seen, run),
    )
