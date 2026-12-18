"""Watch the thread page through the record and agterm's tree every `TREE_SECONDS`. With no
question left, `lem ask page` reports the recorded end (`model/asks/page_cause.py`). A missing
overlay with no end means the owner closed it.

A failed load or another origin ends the wait as a failure. A new path or query on the same
origin can be the owner's click in the Inbox. Keep waiting then, and report an unreadable tree
while waiting for the recorded end.
"""

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Literal

from lem.app.asks import taking
from lem.app.asks.page_wait import TREE_SECONDS
from lem.model.asks import page_end, thread_address
from lem.ports.terminal import Unreadable
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.asks.at_mac import Mac
    from lem.app.asks.page_shown import Shown
    from lem.app.asks.page_where import Where
    from lem.app.asks.thread_page import Thread
    from lem.ports.terminal_pages import Load
    from lem.records.ask_steps import Ended

type How = Literal["stopped", "closed", "failed"]


@dataclass(frozen=True, kw_only=True, slots=True)
class Waited:
    """How the thread's page ended: Lem's end on record, his close of the overlay, or a load
    that failed, with why; and why agterm's tree could not be read, when it could not."""

    how: How
    why: str | None = None
    unseen: str | None = None


def ended_on_record(where: Where, thread: Thread) -> Ended | None:
    """The page's end as the record holds it now, or None while it has none."""
    ask = taking.found(tasks.read(where.state, where.slug), thread.ask)
    page = page_end.page_of(ask, thread.page.number)
    return None if page is None else page.ended


def failure(load: Load, opened: str) -> str | None:
    """Why the page's load failed: agterm's error, or the origin it was taken to; None while it
    loads or shows the thread's origin."""
    if load.state == "failed":
        error = load.error or "agterm gave no error"
        return f"agterm could not load it ({error})"
    moved = thread_address.elsewhere(opened, load.address)
    if moved is None:
        return None
    return f"its address was redirected to {moved}, which agterm does not load in place"


def looked(where: Where, thread: Thread, shown: Shown, mac: Mac) -> Waited | str | None:
    """One look at the record and the tree: the wait's end, why the tree could not be read, or
    None while the thread shows."""
    if ended_on_record(where, thread) is not None:
        return Waited(how="stopped")
    seen = mac.terminal.load(mac.session, shown.overlay)
    if isinstance(seen, Unreadable):
        return seen.why
    if seen is None:
        lem = ended_on_record(where, thread) is not None
        return Waited(how="stopped" if lem else "closed")
    why = failure(seen, thread.address)
    return None if why is None else Waited(how="failed", why=why)


def waited(where: Where, thread: Thread, shown: Shown, mac: Mac) -> Waited:
    """Wait for the thread's page's end, and say how it ended."""
    unseen: str | None = None
    while True:
        look = looked(where, thread, shown, mac)
        if isinstance(look, Waited):
            return replace(look, unseen=unseen)
        unseen = unseen or look
        mac.pause(TREE_SECONDS)
