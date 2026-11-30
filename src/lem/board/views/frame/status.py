"""The status bar (`board_pages.statusbar` on `main`): one live sign, which the page's stream
draws in the browser from the facts the server gives it here. The server knows what is wrong now
(a look at GitHub that failed, a task's file that does not read), when it read the workspace's
files, when it last looked at GitHub and whether a pull request is open; only the browser knows
whether its stream is up and how much time passed since."""

from typing import TYPE_CHECKING, NamedTuple

from lem.board.inputs.layout import Statusbar
from lem.board.views.frame import forge

if TYPE_CHECKING:
    from lem.board.views.world import World

DEMO = "example tasks: no forge is asked"
NOT_ASKED = "GitHub not asked yet"


class Trouble(NamedTuple):
    """What is wrong: each line of it, and the sign's words for it (None when nothing is)."""

    lines: tuple[str, ...]
    said: str | None


def statusbar(world: World, problems: tuple[str, ...] = ()) -> Statusbar:
    """The status bar of `world`: what is wrong, of `problems` and the look at the forge, and
    the facts the live sign reads."""
    wrong = trouble(world, problems)
    looked = None if world.demo else world.forge.looked
    viewer = world.viewer
    return Statusbar(
        problems=wrong.lines,
        bad=wrong.said,
        read=world.clock.now,
        looked=looked,
        look=None if looked else look_said(world),
        open=bool(forge.proposed(world.tasks)),
        fresh=int(forge.FRESH.total_seconds()),
        live=f"live-{viewer.host}-{viewer.workspace}",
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


def look_said(world: World) -> str:
    """The words in place of the look at GitHub, while there is none to count from."""
    return DEMO if world.demo else NOT_ASKED
