"""`lem ask page SLUG ID [--again]`: the ask's questions that still wait, on one `plannotator
annotate` page over the task's session at the Mac, and the page's end read as the owner's answer
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac"; criteria 3, 6, 8 and
12).

The session runs it in the background: it checks the ask (`page_start.py`), opens the page
(`page_made.py`), shows it with no focus taken and marks the session as waiting
(`page_shown.py`), and waits for its end (`page_wait.py`). Plannotator's own end, or his answer on
disk when he closed the overlay after it, is read as `lem ask took --page N` reads it
(`took_page.py`); Lem's stop after an answer elsewhere reads nothing; his close with no answer
marks the ask `dismissed`, and no page of it opens again until he asks for it (`--again`).
Whatever ended it, the page's file goes, its overlay closes, and its program stops.
"""

from contextlib import ExitStack
from typing import TYPE_CHECKING

from lem.app.asks import (
    page_made,
    page_shown,
    page_start,
    page_stop,
    page_wait,
    took_page,
)
from lem.app.asks.page_where import where_of
from lem.app.asks.took_out import PageEnd, Took
from lem.model.asks import page_end
from lem.ports.plannotator_pages import Dismissed
from lem.records.ask_steps import Ended
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.at_mac import Mac
    from lem.app.asks.page_where import Started, Where

CLOSED = (
    "The owner closed the page with no answer. Go on in the chat: its questions still wait in "
    "the Inbox, and no page opens again until he asks for it (then {again})."
)
SAID = (
    ("stopped", "The owner answered elsewhere, and Lem closed the page."),
    ("answered", "The owner answered on the page."),
)


class Paged(Frozen, frozen=True, kw_only=True):
    """What `lem ask page` says: the task, the ask and its page, the page's address, how it
    ended, what `took` said of its answers, why agterm's tree could not be read when it could
    not, and the line the session says in the terminal."""

    task: str
    ask: str
    page: int
    address: str
    ended: Ended
    took: Took | None = None
    unseen: str | None = None
    say: str


def said(started: Started, slug: str, how: Ended) -> str:
    """The line the session says in the terminal at the page's end."""
    if how == page_end.DISMISSED:
        return CLOSED.format(again=f"lem ask page {slug} {started.ask} --again")
    return dict(SAID).get(how, "")


def taken(
    where: Where, started: Started, waited: page_wait.Waited, mac: Mac
) -> tuple[Ended, Took | None]:
    """The page's end read and written: his decision through `took`, his close with no
    answer as `dismissed`, Lem's stop as it is on record."""
    end = Dismissed() if waited.how == "closed" else waited.end
    if end is None:
        return "stopped", None
    asked = PageEnd(ask=started.ask, page=started.page.number, end=end)
    took = took_page.took(where.folder, where.slug, asked, mac.plannotator)
    return (page_end.DISMISSED if isinstance(end, Dismissed) else "answered"), took


def shown_until_end(where: Where, started: Started, mac: Mac) -> Paged:
    """Show the page, wait for its end and read it; take it down whatever ended it."""
    with ExitStack() as stack:
        stack.callback(page_stop.stop_running, started, mac.plannotator)
        shown = page_shown.shown(where, started, mac)
        stack.callback(page_shown.taken_down, shown, mac)
        page_shown.marked(shown, started, mac)
        waited = page_wait.waited(where, started, shown, mac)
        how, took = taken(where, started, waited, mac)
    return Paged(
        task=where.slug,
        ask=started.ask,
        page=started.page.number,
        address=started.running.url,
        ended=how,
        took=took,
        unseen=waited.unseen,
        say=said(started, where.slug, how),
    )


def page(folder: Path, slug: str, asked: tuple[str, bool], mac: Mac) -> Paged:
    """Show the ask `asked` names, with the owner's word to open it again, at the Mac, and read
    its end."""
    ask_id, again = asked
    where = where_of(folder, slug)
    ask = page_start.checked(where, ask_id, mac.plannotator, again=again)
    flags = (again, mac.terminal.presented(mac.session))
    return shown_until_end(
        where, page_made.started(where, ask, mac.plannotator, flags), mac
    )
