"""The page an ask opens at the Mac: the ask's stored file with only the questions that wait, in
a folder of its own, `ask/ID/page-N/`. The criteria's page opens its explainer, the version of
the mockup the owner approved and that file in one review with one Approve; the record names
only the page's own file. With a mockup, the file holds the line `ESC` under its title: in
Annotate mode the first click would pin a comment. A page another Mac presents starts with
`--tailscale`.

The page is written into the ask, with its keys, before the overlay shows it, so an answer
given elsewhere finds it and stops it at once; a write that fails stops the page.
"""

from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.asks import taking
from lem.app.asks.page_where import Started, Where
from lem.kernel import clock
from lem.model.asks import explaining, page_open, page_text
from lem.model.task import explainers
from lem.ports.plannotator import PageFile

if TYPE_CHECKING:
    from lem.ports.plannotator import Page as Running
    from lem.ports.plannotator import Plannotator
    from lem.records.ask_steps import Page
    from lem.records.asks import Ask

# The name of a page's folder and file in its ask's folder: `ask/ID/page-N/page.md`.
NAME = "page"
# The line the questions of the criteria's page with a version of the mockup hold first: the review
# opens in Annotate mode, and a click reaches the mockup only after Esc
# (`reports/01-proof.md` of the task clickable-mockup-before-the-yes, 2026-12-14).
ESC = "Press Esc, then click the mockup"


def before(where: Where, ask: Ask) -> tuple[str, ...]:
    """The documents the page of `ask` shows before its text, each by its absolute path in the
    task's folder: of the criteria's ask, its explainer, then the version of the mockup the
    owner approved; none for an ask that is no criteria's ask."""
    if ask.criteria is None:
        return ()
    return (*explainer_of(where, ask), *version_of(where, ask))


def explainer_of(where: Where, ask: Ask) -> tuple[str, ...]:
    """The explainer of the criteria's `ask`; none for one that names none (Lem 0.4.26) and for
    one whose explainer is past the size the review opens (one Lem 0.4.29 placed, whose page
    keeps its link line)."""
    name = ask.explainer
    if name is None:
        return ()
    path = (where.folder / explainers.relative(name)).absolute()
    if explainers.too_large("criteria", path.stat().st_size):
        return ()
    return (str(path),)


def version_of(where: Where, ask: Ask) -> tuple[str, ...]:
    """The version of the mockup the criteria's `ask` shows, at the top of the task's folder;
    none for one that shows none."""
    if ask.mockup is None:
        return ()
    return (str((where.folder / ask.mockup).absolute()),)


def text_of(where: Where, ask: Ask) -> str:
    """The text of the page: the ask's stored file with only the questions that still wait,
    and the line `ESC` under its title when the page shows a version of the mockup."""
    stored = where.folder / ask.path
    text = page_text.shown(
        stored.read_text(encoding="utf-8"), page_open.waiting(ask), str(stored)
    )
    if ask.criteria is None or ask.mockup is None:
        return text
    return explaining.under_title(text, ESC)


def annotated(
    where: Where, ask: Ask, plannotator: Plannotator, *, tailscale: bool
) -> Running:
    """Start the page of the ask's stored file with only the questions that still wait, after
    its explainer and the version of the mockup it shows when it is the criteria's ask."""
    stored = where.folder / ask.path
    first = before(where, ask)
    files = PageFile(folder=str(stored.parent), name=NAME, before=first)
    return plannotator.annotate(files, text_of(where, ask), tailscale=tailscale)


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
