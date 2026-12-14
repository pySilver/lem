"""The status bar (`board_pages.statusbar` on `main`): one live sign, which the page's stream
draws in the browser from the facts the server gives it here. The server knows what is wrong now
(a look at GitHub that failed, a task's file that does not read), when it read the workspace's
files, when it last looked at GitHub, and which open pull requests a missed look starves
(`starved.py`); only the browser knows whether its stream is up and how much time passed since.
With no pull request open the board looks at no pull request, and the sign's details say so in
place of the last look's age; its hourly look at Lem's releases (`board/release_look.py`) is no
look at a pull request. At the footer's right end stands the release of the Lem that serves the
board, which the server reads once at its start."""

from typing import TYPE_CHECKING, NamedTuple

from lem.board.inputs.layout import Statusbar
from lem.board.views.frame import starved
from lem.kernel import release

if TYPE_CHECKING:
    from lem.board.views.world import World

DEMO = "example tasks: no forge is asked"
NOT_ASKED = "GitHub not asked yet"
IDLE = "no pull request is open; the board looks at none"


class Trouble(NamedTuple):
    """What is wrong: each line of it, and the sign's words for it (None when nothing is)."""

    lines: tuple[str, ...]
    said: str | None


def statusbar(world: World, problems: tuple[str, ...] = ()) -> Statusbar:
    """The status bar of `world`: what is wrong, of `problems` and the look at the forge, and
    the facts the live sign reads."""
    wrong = trouble(world, problems)
    asking = starved.asking(world)
    hungry = starved.starved(world)
    looked = world.forge.looked if asking else None
    viewer = world.viewer
    return Statusbar(
        problems=wrong.lines,
        bad=wrong.said,
        read=world.clock.now,
        looked=looked,
        look=None if looked else look_said(world, asking=asking),
        missed=round(max(hungry.values())) if hungry else None,
        warning=starved.warning(world, hungry) if hungry else None,
        live=f"live-{viewer.host}-{viewer.workspace}",
        version=release.running(),
    )


def trouble(world: World, problems: tuple[str, ...]) -> Trouble:
    """Every line of what is wrong, and the sign's words for it: the first failure in its own
    words, or how many task files do not read, and how many more things are wrong beside it."""
    failed = (world.forge.problem,) if world.forge.problem else ()
    files = tuple(line for line in problems if line in world.unread)
    others = tuple(line for line in problems if line not in world.unread)
    failures = (*failed, *others)
    words = told((*failures, *files_said(len(files))))
    return Trouble((*failures, *files), words)


def told(said: tuple[str, ...]) -> str | None:
    """The first of what is wrong in its words, and how many more things are (`· 1 more`)."""
    if not said:
        return None
    first, *rest = said
    return f"{first} · {len(rest)} more" if rest else first


def files_said(count: int) -> tuple[str, ...]:
    """How many task files do not read (`1 file does not read`), when any does not."""
    if not count:
        return ()
    return ("1 file does not read" if count == 1 else f"{count} files do not read",)


def look_said(world: World, *, asking: bool) -> str:
    """The words in place of the look at GitHub, while there is none to count from: a board
    of example tasks, no pull request open (`asking` false), or no look yet."""
    if world.demo:
        return DEMO
    return NOT_ASKED if asking else IDLE
