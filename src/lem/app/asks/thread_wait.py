"""The wait of a thread's page over the task's session, told apart from the record and agterm's
tree (`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`, task 2; criteria 2 and 8):

- Lem's end on record: no question of the ask waits after his answer, in the Inbox or typed in
  the session, or a withdrawal closed the ask (`lem ask close`, an ask put again). The thread
  page has no program of its own to stop: it reads that end, and `lem ask page` reports its
  cause (`model/asks/page_cause.py`).
- His close of the overlay: no overlay of the session shows the page any more, and no end is on
  record.
- A load that fails: agterm's tree says `failed`, or the page shows another origin than the
  address it opened, as after a redirect to `plannotator.localhost`. A page of the same origin
  with another path or query, as after his click on the Inbox link at its top left, waits on
  (question 9 of the plan talk).

The record and the tree are read every `TREE_SECONDS`, as an annotate page's tree is. A tree that
cannot be read is said, and the wait goes on for the end on record.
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
