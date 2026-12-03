"""The ends of the Plannotator port's pages: the one decision line a page prints when the owner
answers, read as the record of its kind, and the stop of a page.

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
from lem.kernel.errors import Fault
from lem.ports.plannotator_facts import FactsEnd
from lem.ports.plannotator_interview import InterviewEnd
from lem.ports.plannotator_pages import AnnotateEnd

if TYPE_CHECKING:
    from lem.ports.plannotator import Page, PageKind

# The decoder of each kind's end: a union is no `type` a function can take.
ANNOTATE: msgspec.json.Decoder[AnnotateEnd] = msgspec.json.Decoder(AnnotateEnd)
INTERVIEW: msgspec.json.Decoder[InterviewEnd] = msgspec.json.Decoder(InterviewEnd)
FACTS: msgspec.json.Decoder[FactsEnd] = msgspec.json.Decoder(FactsEnd)


class PageEnds(PageOpens):
    """The end of a page, read as the decision of its kind, and its stop."""

    def annotated(self, page: Page, seconds: float) -> AnnotateEnd | None:
        """The owner's decision on an annotate page."""
        return self.ended(page, seconds, "annotate", ANNOTATE)

    def interviewed(self, page: Page, seconds: float) -> InterviewEnd | None:
        """The owner's answers on an interview page."""
        return self.ended(page, seconds, "interview", INTERVIEW)

    def checked(self, page: Page, seconds: float) -> FactsEnd | None:
        """The owner's facts on a facts page."""
        return self.ended(page, seconds, "facts", FACTS)

    def stop(self, page: Page) -> None:
        """End the page's program, whatever the owner did on it; a page of an earlier command
        that holds its decision ends on its own, and its id may be another process's."""
        held = self.held.get(page.pid)
        if held is None and decided(page):
            return
        stop(page.pid, held)

    def ended[End](
        self,
        page: Page,
        seconds: float,
        kind: PageKind,
        shape: msgspec.json.Decoder[End],
    ) -> End | None:
        """The page's decision as `shape`, or None while it runs after `seconds`; a page of
        an earlier command that holds its decision is read at once."""
        if page.kind != kind:
            raise Fault(f"{page.document} is a {page.kind} page, not an {kind} page")
        held = self.held.get(page.pid)
        if held is None and decided(page):
            return decision(page, shape)
        if not gone(page.pid, held, seconds):
            return None
        return decision(page, shape)
