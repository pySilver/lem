"""The breaker's document under the question of its Inbox message, the decision first (criterion 7
of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, and the second chart of its
"How it works"): the parts "The options" and "The recommendation" of `breaker-N.md` as they are,
then each other part, a heading the template does not name too, in a closed fold titled with its
heading, in the order of the document, so that no line of it is lost (`breaker_cut.py`). With no
document that reads, the line of the breaker that holds the task stands there instead.

Each part goes through `model/criteria/unblocked.py`, so a `:::` line of the document shows as
text and the message holds Lem's one question.
"""

from html import escape
from typing import TYPE_CHECKING

from lem.addons.inbox import stops
from lem.addons.inbox.breaker_cut import Part, parts_of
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


def shown(text: str) -> tuple[str, ...]:
    """The breaker's document as its message shows it under the question: its options and its
    recommendation, then each other part folded, in the document's order."""
    parts = parts_of(text)
    first = (whole(part) for named in SHOWN for part in parts if part.named == named)
    rest = (folded(part) for part in parts if part.named not in SHOWN)
    return (*first, *rest)


def under(found: RowFacts, document: str | None) -> tuple[str, ...]:
    """What stands under the breaker's question: its document `document` as `shown` gives it,
    or with no document that reads the line of the breaker that holds the task."""
    if document:
        return shown(document)
    return (unblocked(stops.breaker(found)),)
