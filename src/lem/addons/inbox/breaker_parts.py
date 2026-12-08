"""The breaker's document around the question of its Inbox message (criterion 7 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, criterion 12 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): above the question, the case in the words
of the document, its text before the first `## ` heading (its `# ` title in bold, the callout of
what stopped and why, and the outcome in two sentences); under it, the parts "The options" and
"The recommendation" of `breaker-N.md` as they are, then each other part, a heading the template
does not name too, in a closed fold titled with its heading, in the order of the document, so that
no line of it is lost (`breaker_cut.py`). A document with no text before its first heading opens
with what stopped, the breaker's own line; with no document that reads, the line of the breaker
that holds the task opens the message instead, as the owner's Help is its question then.

Each part goes through `model/criteria/unblocked.py`, so a `:::` line of the document shows as
text and the message holds Lem's one question.
"""

from html import escape
from typing import TYPE_CHECKING

from lem.addons.inbox import stops
from lem.addons.inbox.breaker_cut import UNTITLED, Part, parts_of
from lem.model.asks.criteria_page import fold
from lem.model.criteria.unblocked import unblocked

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts

# The parts the owner reads under the question, in this order, by the words their headings
# open with (`model/decisions/parts.py`).
SHOWN = ("the options", "the recommendation")


def text_of(rows: tuple[str, ...]) -> str:
    """Lines of the document as one text, each line that would open a block of the Inbox
    unblocked."""
    return unblocked("\n".join(rows).strip("\n"))


def folded(part: Part) -> str:
    """The part in a closed fold titled with its heading's words, its heading left out."""
    title = escape(part.title, quote=False)
    empty = f"<details>\n<summary>{title}</summary>\n\n</details>"
    return fold(title, text_of(part.body)) or empty


def whole(part: Part) -> str:
    """The part as it is, its heading first."""
    return text_of((part.heading or "", *part.body))


def case_of(part: Part) -> str:
    """The text before the document's first heading, its `# ` title in bold first."""
    title = "" if part.title == UNTITLED else f"**{part.title}**"
    shown = (unblocked(title), text_of(part.body))
    return "\n\n".join(one for one in shown if one)


def shown(text: str) -> tuple[str, ...]:
    """The breaker's document as its message shows it under the question: its options and its
    recommendation, then each other part folded, in the document's order; its text before the
    first heading opens the message (`opening`)."""
    parts = [part for part in parts_of(text) if part.heading is not None]
    first = (whole(part) for named in SHOWN for part in parts if part.named == named)
    rest = (folded(part) for part in parts if part.named not in SHOWN)
    return (*first, *rest)


def opening(found: RowFacts, document: str | None) -> str:
    """The lines of the case above the breaker's question: the text of `document` before its
    first heading; what stopped, for a document with none; the line of the breaker that holds
    the task, with no document that reads."""
    if not document:
        return unblocked(stops.breaker(found))
    leads = (part for part in parts_of(document) if part.heading is None)
    lead = next(leads, None)
    if lead is None:
        return unblocked(stops.what(found))
    return case_of(lead)


def under(document: str | None) -> tuple[str, ...]:
    """What stands under the breaker's question: its document `document` as `shown` gives it,
    or nothing with no document that reads, whose line opens the message."""
    return shown(document) if document else ()
