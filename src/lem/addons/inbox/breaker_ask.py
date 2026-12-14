"""The question of a breaker's Inbox message (criteria 13 and 14 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): the options of its document, each by its
label, then Start again and Drop, its prompt their letters ("A, B, Start again or Drop?"); with a
`Recommended:` line, the label exactly as its choice writes it, and a `Why:` line, its reason in
one line, when the part "The recommendation" names one of them (`model/decisions/options.py`). A
document with no options, and a breaker with no document that reads, ask Help, Start again or Drop
(`body.question`), with no recommendation.

The owner's pick of an option is his help: the Inbox gives back the bare label (`body.CHOICES`),
and the task's session records it as his decision (`skills/lem/stages/breaker.md`, "After it").
His pick of Start again is no decision: the session runs `lem task again SLUG --reply ID`
(`skills/lem/stages/again.md`), and `lem decisions log` refuses that pick. A document of the
release before keeps its words, and its callout, which `breaker_parts.opening` copies as it is,
may still name `/lem park`. The stored question of the breaker keeps its options, which the
record reads (`model/task/breaker_question.py`).
"""

from typing import TYPE_CHECKING

from lem.addons.inbox import body, breaker_parts, recommend
from lem.addons.inbox.breaker_cut import parts_of
from lem.model.decisions.options import Recommended, options_of, recommended

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts

OPTIONS = "the options"
RECOMMENDATION = "the recommendation"


def lines_of(document: str, named: str) -> tuple[str, ...]:
    """The lines of the part `named` of `document`, the first one of that name; none when it
    has no such part."""
    found = (part.body for part in parts_of(document) if part.named == named)
    return next(found, ())


def prompt_of(labels: tuple[str, ...]) -> str:
    """The question's prompt: the letters of the options `labels`, then Start again and
    Drop."""
    letters = ", ".join(label[0] for label in labels)
    return f"{letters}, Start again or Drop?"


def block(labels: tuple[str, ...], said: Recommended | None, places: str) -> str:
    """The question block of the options `labels`, with the pairs `places` above its choices
    and the recommendation `said` under them."""
    choices = (*labels, body.AGAIN, body.DROP)
    inside = body.inside_of((places,), choices, recommend.lines(said))
    return f":::question\n{prompt_of(labels)}\n\n{inside}\n:::"


def question(found: RowFacts, document: str | None, places: str = "") -> str:
    """The breaker's question: the options of `document`, Start again and Drop, with its
    recommendation; Help, Start again or Drop with no options."""
    labels = options_of(lines_of(document, OPTIONS)) if document else ()
    if not labels:
        return body.question(found, places)
    said = recommended(lines_of(document or "", RECOMMENDATION), labels)
    return block(labels, said, places)


def asked(found: RowFacts, document: str | None, places: str) -> tuple[str, ...]:
    """The breaker's message around its question: the case from its document `document`
    (`breaker_parts.opening`), the question with the pairs `places`, and the document's parts
    under it."""
    said = question(found, document, places)
    case = breaker_parts.opening(found, document)
    return (case, said, *breaker_parts.under(document))
