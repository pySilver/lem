"""The status bar (`board_pages.statusbar` on `main`): what did not read, when the workspace's
files were read and how many entries their journals hold, and the look at the forge.

The line about the forge is drawn from the task records and `forge.json` at each draw, with no
part of it from the server's duties: with no pull request open it says the board asks GitHub
nothing, and with no look for two intervals at an open pull request it warns
(`app/owner/forge_open.py`), also while the duties do not run, with the last look that failed in
its hover when that look is newer than the last good one."""

from typing import TYPE_CHECKING

from lem.app.owner import forge_open
from lem.board.inputs import clock
from lem.board.inputs.layout import Statusbar

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.board.views.world import World

ASKS = "The board asks GitHub itself"
DEMO = (
    "example tasks: no forge is asked",
    "A board of example tasks asks GitHub nothing",
)
IDLE = "no pull request is open; the board asks GitHub nothing"
WARNED = (
    f"{ASKS} every {clock.length(forge_open.LOOK_SECONDS)} while a pull request is open; no "
    "look came for two of those intervals, so a merge or a close there is not recorded until "
    "a look comes"
)


def statusbar(world: World, problems: tuple[str, ...] = ()) -> Statusbar:
    """The status bar: what did not read, when the files were read, how many entries, and
    the look at the forge."""
    entries = sum(len(seen.record.journal) for seen in world.tasks)
    noun = "entry" if entries == 1 else "entries"
    said = forge_said(world)
    viewer = world.viewer
    return Statusbar(
        problems=problems,
        read=clock.gone(world.clock.now, world.clock.now),
        events=f"{entries} {noun}",
        forge=said[0],
        forge_title=said[1],
        forge_bad=said[2],
        live=f"live-{viewer.host}-{viewer.workspace}",
    )


def forge_said(world: World) -> tuple[str, str, bool]:
    """The look at the forge in words, its hover, and whether it failed: for a board of example
    tasks, with no pull request open, while `forge.json` does not read, for a missed look, and
    else the age of the last look."""
    if world.demo:
        return DEMO[0], DEMO[1], False
    records = tuple(seen.record for seen in world.tasks)
    problem = world.forge.problem
    if not forge_open.numbered(records):
        return idle(problem)
    if problem is not None:
        return problem, f"{ASKS} while a pull request is open", True
    hungry = forge_open.starved(records, world.forge.looks, world.clock.now)
    if hungry:
        return warned(hungry, warning_title(world))
    return asked(world)


def idle(problem: str | None) -> tuple[str, str, bool]:
    """With no pull request open: the board asks GitHub nothing, and a `forge.json` that does
    not read follows in red."""
    title = f"{ASKS}, a few minutes apart, while a task is open with a pull request"
    if problem is None:
        return IDLE, title, False
    return f"{IDLE}; {problem}", title, True


def warned(hungry: Mapping[int, float], title: str) -> tuple[str, str, bool]:
    """The pull requests a missed look starves, each by its number, with the age of the
    longest, and the hover `title`."""
    named = listed(sorted(hungry))
    age = clock.length(max(hungry.values()))
    return f"{named} got no look for {age}", title, True


def warning_title(world: World) -> str:
    """The warning's hover, with the last look that failed, at its clock time and in the
    forge's words, when it is newer than the last good look."""
    found = world.forge
    failed, good = found.failed, found.looked
    if failed is None or found.failure is None:
        return WARNED
    if good is not None and failed <= good:
        return WARNED
    at = clock.stamp(failed, world.clock.now, world.clock.zone)
    return f"{WARNED}; the look at {at} failed: {found.failure}"


def listed(numbers: list[int]) -> str:
    """`pull request 117`, `pull requests 117 and 118`, or `pull requests 117, 118 and 119`."""
    shown = [str(number) for number in numbers]
    last = shown.pop()
    if not shown:
        return f"pull request {last}"
    head = ", ".join(shown)
    return f"pull requests {head} and {last}"


def asked(world: World) -> tuple[str, str, bool]:
    """The age of the last look, or that GitHub was not asked yet."""
    looked = world.forge.looked
    if looked is not None:
        ago = clock.ago((world.clock.now - looked).total_seconds())
        title = (
            f"{ASKS}, a few minutes apart, while a pull request is open; a merge or a close "
            "there is recorded at once, and the task's session is woken"
        )
        return f"the board looked at GitHub {ago}", title, False
    title = f"{ASKS}, a few minutes apart, while a task is open with a pull request"
    return "GitHub was not asked yet", title, False
