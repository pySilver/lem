"""A page of an ask shown over the task's session at the Mac, and taken down at its end
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac" and "The waiting
mark"; criteria 3 and 12).

The page opens in the session's agterm overlay with no focus taken, and the session is marked as
waiting for the owner; the page's small file under the session's agterm id tells the Stop hook
to keep that mark while the page's program runs (`hooks/page_mark.py`). An overlay agterm does not
open (its slot shows another page or a program) ends the page as Lem's stop, before any answer,
and the command is refused. At the page's end its file goes, and its overlay closes while it
still shows the page.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.asks import page_stop
from lem.hooks import page_mark
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.at_mac import Mac
    from lem.app.asks.page_where import Started, Where


@dataclass(frozen=True, kw_only=True, slots=True)
class Shown:
    """A page shown over the session: its overlay's page id and its small file."""

    overlay: str
    marker: Path | None


def not_shown(where: Where, started: Started, mac: Mac, why: str) -> Refusal:
    """Stop the page agterm did not show, and say why."""
    page_stop.stopped(where, started, mac.plannotator)
    again = f"lem ask page {where.slug} {started.ask}"
    return Refusal(
        "page-not-shown",
        f"agterm did not show the page over the session ({why}), so Lem stopped it; its "
        "questions still wait in the Inbox",
        f"once the session's overlay is free, {again}",
    )


def shown(where: Where, started: Started, mac: Mac) -> Shown:
    """Show the page over the session with no focus taken; a page agterm does not show is
    stopped, and refused."""
    try:
        overlay = mac.terminal.overlay(mac.session, started.running.url)
    except Unanswered as unanswered:
        raise not_shown(where, started, mac, unanswered.said) from unanswered
    return Shown(overlay=overlay, marker=page_mark.path(mac.temporary, mac.session))


def marked(shown_page: Shown, started: Started, mac: Mac) -> None:
    """Mark the session as waiting for the owner, and write the page's file for the Stop
    hook."""
    mac.terminal.mark(mac.session, "waiting")
    if shown_page.marker is not None:
        page_mark.write(shown_page.marker, started.running.pid, started.key())


def taken_down(shown_page: Shown, mac: Mac) -> None:
    """Remove the page's file, and close its overlay while it still shows the page."""
    if shown_page.marker is not None:
        page_mark.remove(shown_page.marker)
    try:
        mac.terminal.close_overlay(mac.session, shown_page.overlay)
    except Unanswered:
        return
