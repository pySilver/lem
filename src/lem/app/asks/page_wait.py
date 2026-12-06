"""The wait for the end of a page an ask opened at the Mac, told apart from the record and the
tree, never from a guess (`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the
Mac"; decision 5 of the plan's ladder):

- Plannotator's own end: the owner answered, approved, sent his notes or closed the page inside
  it, and its program printed its decision line.
- Lem's stop: his answer typed in the terminal (or, for an ask of Lem 0.4.23, sent from the
  Inbox), a withdrawal, or "go alone" or "busy" wrote the page's end as `stopped` before it
  stopped the program, which then ends with no decision; the page is read as stopped, with no
  read of a decision and no fault, and `lem ask page` reports the cause (`page.py`).
- His close of agterm's overlay, which leaves the program running: while the page runs, the
  session's tree is read every `TREE_SECONDS` for the overlay it opened. When that overlay is
  gone and no end of the page is on record, a whole decision line on disk is his answer, as by
  Plannotator's own end; only with none is the page closed with no answer.

A tree that cannot be read is said, and the wait goes on for the page's own end, with no guess of
a close. A program that ends with no decision while no stop of Lem's is on record is a fault.
"""

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Literal

from lem.app.asks import taking
from lem.model.asks import page_end
from lem.ports.faults import Unanswered
from lem.ports.terminal import Unreadable
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.asks.at_mac import Mac
    from lem.app.asks.page_shown import Shown
    from lem.app.asks.page_where import Started, Where
    from lem.ports.plannotator_pages import AnnotateEnd
    from lem.records.ask_steps import Ended

# How often the tree is read for the page's overlay while the page runs, in seconds: "every few
# seconds" of the plan, an unmeasured estimate. Up to 5 tasks with a page each make about 1.7
# reads of agterm's tree a second on one Mac.
TREE_SECONDS = 3.0

type How = Literal["decision", "stopped", "closed"]


@dataclass(frozen=True, kw_only=True, slots=True)
class Waited:
    """How the page ended: its decision, Lem's stop, or the close of its overlay with no
    decision; the decision when there is one, and why agterm's tree could not be read, when it
    could not."""

    how: How
    end: AnnotateEnd | None = None
    unseen: str | None = None


def ended_on_record(where: Where, started: Started) -> Ended | None:
    """The page's end as the record holds it now, or None while it has none."""
    ask = taking.found(tasks.read(where.state, where.slug), started.ask)
    page = page_end.page_of(ask, started.page.number)
    return None if page is None else page.ended


def program_ended(where: Where, started: Started, end: AnnotateEnd | None) -> Waited:
    """The wait's end once the page's program ended, with its decision or none."""
    if ended_on_record(where, started) == "stopped":
        return Waited(how="stopped")
    if end is None:
        raise Unanswered(
            "plannotator",
            f"the page {started.key()} ended with no decision, and no stop of Lem's is on "
            "record",
        )
    return Waited(how="decision", end=end)


def overlay_gone(where: Where, started: Started, mac: Mac) -> Waited | None:
    """The wait's end when the overlay is gone: his answer on disk, or his close with no
    answer; None while an end on record (Lem's stop) is on its way."""
    if ended_on_record(where, started) is not None:
        return None
    decided = mac.plannotator.decided(started.running)
    if decided is not None:
        return Waited(how="decision", end=decided)
    return Waited(how="closed")


def looked(
    where: Where, started: Started, shown: Shown, mac: Mac
) -> Waited | str | None:
    """One look at the tree: the wait's end when the overlay is gone, why the tree could not be
    read, or None while the overlay shows the page."""
    seen = mac.terminal.overlays(mac.session)
    if isinstance(seen, Unreadable):
        return seen.why
    if shown.overlay in seen:
        return None
    return overlay_gone(where, started, mac)


def wait_once(
    where: Where, started: Started, shown: Shown, mac: Mac
) -> Waited | str | None:
    """Wait up to `TREE_SECONDS` for the program's end, then look at the tree: the wait's end,
    why the tree could not be read, or None while the page waits."""
    try:
        end = mac.plannotator.annotated(started.running, TREE_SECONDS)
    except Unanswered:
        return program_ended(where, started, None)
    if end is not None:
        return program_ended(where, started, end)
    return looked(where, started, shown, mac)


def waited(where: Where, started: Started, shown: Shown, mac: Mac) -> Waited:
    """Wait for the page's end, and say how it ended."""
    unseen: str | None = None
    while True:
        look = wait_once(where, started, shown, mac)
        if isinstance(look, Waited):
            return replace(look, unseen=unseen)
        unseen = unseen or look
