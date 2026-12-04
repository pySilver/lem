"""The ends of the Plannotator port's pages: the one decision line an annotate page prints when
the owner answers, read as its record, and the stop of a page.

An end is read from the page's files once its program ended, so a later command of Lem reads
the end of a page an earlier one opened (`plannotator_process`). Such a page is known by its
process id alone, and the system may give that id to another process once the page's program
ended: so for it the decision in its output is read first, and a page that holds one gets no
signal.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.adapters.plannotator_pages import PageOpens
from lem.adapters.plannotator_process import decided, decision
from lem.adapters.plannotator_stop import gone, stop
from lem.ports.plannotator_pages import AnnotateEnd

if TYPE_CHECKING:
    from lem.ports.plannotator import Page

# The decoder of an annotate page's end: a union is no `type` a function can take.
ANNOTATE: msgspec.json.Decoder[AnnotateEnd] = msgspec.json.Decoder(AnnotateEnd)


class PageEnds(PageOpens):
    """The end of a page, read as the owner's decision, and its stop."""

    def annotated(self, page: Page, seconds: float) -> AnnotateEnd | None:
        """The owner's decision on an annotate page, or None while it runs after `seconds`;
        a page of an earlier command that holds its decision is read at once."""
        held = self.held.get(page.pid)
        if held is None and decided(page):
            return decision(page, ANNOTATE)
        if not gone(page.pid, held, seconds):
            return None
        return decision(page, ANNOTATE)

    def decided(self, page: Page) -> AnnotateEnd | None:
        """The decision the page printed, read while its program may still run: a whole line
        of its output; None while it printed none."""
        return decision(page, ANNOTATE) if decided(page) else None

    def stop(self, page: Page) -> None:
        """End the page's program, whatever the owner did on it; a page of an earlier command
        that holds its decision ends on its own, and its id may be another process's."""
        held = self.held.get(page.pid)
        if held is None and decided(page):
            return
        stop(page.pid, held)
