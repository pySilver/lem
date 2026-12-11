"""The fakes of a page over the task's session for the cases of `lem ask page`: `Pages` runs a
page for a number of waits, then ends it with the end the case set, and ends a page Lem stopped
with no decision; `Tree` runs one act of the owner's (or of another session) at its first look,
as a page's overlay is read while the page runs."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from fakes.plannotator import FakePlannotator
from fakes.terminal import FakeTerminal
from lem.app.asks import page
from lem.app.asks.at_mac import Mac
from lem.ports.faults import Unanswered
from lem.ports.terminal import Pane
from unit.asks import world

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.ports.plannotator import Page
    from lem.ports.plannotator_pages import AnnotateEnd
    from lem.ports.terminal import Unreadable

SESSION = "7174E6F7-D29C-40DB-83AD-E83B8407A521"


@dataclass
class Pages(FakePlannotator):
    """The page runs `rounds` waits of `lem ask page`, then ends with the end the case set; a
    page Lem stopped ends with no decision, as a term to its program leaves none."""

    rounds: int = 0

    def annotated(self, page: Page, seconds: float) -> AnnotateEnd | None:
        if page in self.stopped:
            raise Unanswered("plannotator", "the page ended with no decision")
        if self.rounds > 0:
            self.rounds -= 1 if seconds else 0
            return None
        return super().annotated(page, seconds)


@dataclass
class Tree(FakeTerminal):
    """agterm's tree, which runs the act `then` at its first look."""

    then: Callable[[], object] | None = None

    def overlays(self, session: str) -> tuple[str, ...] | Unreadable:
        act, self.then = self.then, None
        if act is not None:
            act()
        return super().overlays(session)


def pages() -> Pages:
    """The page's program, and the Inbox, of the session `world.SESSION`."""
    return Pages(session=world.SESSION)


def tree() -> Tree:
    """agterm's tree, with the task's session in it."""
    return Tree(panes={SESSION: Pane(id=SESSION, name=world.SLUG)})


def mac_of(fake: Pages, terminal: Tree, tmp_path: Path) -> Mac:
    """The Mac of the task's session, whose pause between two looks of a thread's page takes no
    time."""
    return Mac(
        plannotator=fake,
        terminal=terminal,
        session=SESSION,
        temporary=str(tmp_path / "tmp"),
        pause=lambda _: None,
    )


def shown(checkout: Path, ask: str, mac: Mac, *, again: bool = False) -> page.Paged:
    """`lem ask page SLUG ASK` in the task's session."""
    return page.page(checkout, world.SLUG, (ask, again), mac)
