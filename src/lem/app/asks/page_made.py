"""The page an ask opens at the Mac, started and written into the ask
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac" and "One answer,
wherever it comes from").

The page is `plannotator annotate` of the ask's stored file with only the questions that still
wait, in a folder of its own, `ask/ID/page-N/`, so a picture the stored copy names by its absolute
path shows on it too. The criteria's page opens its explainer first, from its place in the task's
folder, and that file after it, in one review with one Approve
(`docs/plans/2026-12-11-visual-pages-for-criteria-and-questions.md`, task 2); the `Page` on record
still names only the page's own file, so no record changes form. With a version of the mockup the
owner approved (`Ask.mockup`), the criteria's page opens it between the explainer and that file,
the order task 1 (b) of `docs/plans/2026-12-14-clickable-mockup-before-the-yes.md` proved. The
review opens each document in Plannotator's Annotate mode, where his first click on the mockup pins
a comment, so that file holds one line under its title first, `ESC`, which Lem writes (task 3 of
that plan; decision 16 of its task's record). Every other page opens its one
file, an ask with an explainer that is no criteria's ask too. The page of a session another Mac
presents opens on that Mac, which reaches it only over the tailnet, so it starts with
`--tailscale` (criterion 8). It is written into the ask, with its own list of keys, before the
overlay shows it, so an answer given elsewhere at once finds it and stops it; a write that fails
stops the page.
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
