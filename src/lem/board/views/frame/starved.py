"""The missed look of the status bar's live sign: whether the board looks at its pull requests
now (a board of real tasks with a pull request open), the open pull requests a missed look starves
by the one rule of `app/owner/forge_open.py` (no look for two look intervals), and the hover that
names them.

It is read from the task records and `forge.json` at each draw, with no part of it from the
server's duties, so it shows also while the duties do not run."""

from typing import TYPE_CHECKING

from lem.app.owner import forge_open
from lem.board.inputs import clock

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.board.views.world import World

WARNED = (
    f"The board asks GitHub itself every {clock.length(forge_open.LOOK_SECONDS)} while a pull "
    "request is open; no look came for two of those intervals, so a merge or a close there is "
    "not recorded until a look comes"
)


def asking(world: World) -> bool:
    """Whether the board looks at its pull requests now: a board of real tasks, with one open."""
    records = (seen.record for seen in world.tasks)
    return not world.demo and bool(forge_open.numbered(records))


def starved(world: World) -> dict[int, float]:
    """Each open pull request a missed look starves now, and the seconds it waited; none while
    the board looks at no pull request."""
    if not asking(world):
        return {}
    records = tuple(seen.record for seen in world.tasks)
    return forge_open.starved(records, world.forge.looks, world.clock.now)


def warning(world: World, hungry: Mapping[int, float]) -> str:
    """The hover of a missed look: the pull requests it starves, each by its number, why that
    counts, and the last look that failed, at its clock time and in the forge's words, when it
    is newer than the last good look."""
    said = f"{listed(sorted(hungry))}: {WARNED}"
    found = world.forge
    failed, good = found.failed, found.looked
    if failed is None or found.failure is None:
        return said
    if good is not None and failed <= good:
        return said
    at = clock.stamp(failed, world.clock.now, world.clock.zone)
    return f"{said}; the look at {at} failed: {found.failure}"


def listed(numbers: list[int]) -> str:
    """`Pull request 117`, `Pull requests 117 and 118`, or `Pull requests 117, 118 and 119`."""
    shown = [str(number) for number in numbers]
    last = shown.pop()
    if not shown:
        return f"Pull request {last}"
    head = ", ".join(shown)
    return f"Pull requests {head} and {last}"
