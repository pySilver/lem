"""The page an ask opens at the Mac, started and written into the ask
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac" and "One answer,
wherever it comes from").

The page is `plannotator annotate` of the ask's stored file with only the questions that still
wait, in a folder of its own, `ask/ID/page-N/`, so a picture the stored copy names by its absolute
path shows on it too. The page of a session another Mac presents opens on that Mac, which reaches
it only over the tailnet, so it starts with `--tailscale` (criterion 8). It is written into the
ask, with its own list of keys, before the overlay shows it, so an answer given elsewhere at once
finds it and stops it; a write that fails stops the page.
"""

from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.asks import taking
from lem.app.asks.page_where import Started, Where
from lem.kernel import clock
from lem.model.asks import page_open, page_text
from lem.ports.plannotator import PageFile

if TYPE_CHECKING:
    from lem.ports.plannotator import Page as Running
    from lem.ports.plannotator import Plannotator
    from lem.records.ask_steps import Page
    from lem.records.asks import Ask

# The name of a page's folder and file in its ask's folder: `ask/ID/page-N/page.md`.
NAME = "page"


def annotated(
    where: Where, ask: Ask, plannotator: Plannotator, *, tailscale: bool
) -> Running:
    """Start the page of the ask's stored file with only the questions that still wait."""
    stored = where.folder / ask.path
    text = page_text.shown(
        stored.read_text(encoding="utf-8"), page_open.waiting(ask), str(stored)
    )
    files = PageFile(folder=str(stored.parent), name=NAME)
    return plannotator.annotate(files, text, tailscale=tailscale)


def recorded(where: Where, ask: Ask, running: Running, *, again: bool) -> Page:
    """Write the page that runs into the ask; `again` is the owner's word to open it again."""
    path = str(Path(running.document).relative_to(where.folder))
    ran = (path, running.url, running.pid)
    page = page_open.made(ask, ran, clock.now())
    asked = (where.slug, again)
    taking.wrote(
        where.state,
        where.slug,
        ask.id,
        lambda current: page_open.recorded(page, asked, current),
    )
    return page


def started(
    where: Where, ask: Ask, plannotator: Plannotator, flags: tuple[bool, bool]
) -> Started:
    """Open the page of the ask's questions that wait, and write it into the ask; `flags` are
    the owner's word to open it again and whether it starts on the tailnet."""
    again, tailscale = flags
    with ExitStack() as stack:
        running = annotated(where, ask, plannotator, tailscale=tailscale)
        stack.callback(plannotator.stop, running)
        page = recorded(where, ask, running, again=again)
        stack.pop_all()
    return Started(ask=ask.id, page=page, running=running)
