"""The Markdown of the criteria's ask, the decision first (criterion 1 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, and the first chart of its
"How it works"): a first heading of its own; the question, "Approve the criteria of SLUG?", with
the line that says why the request is not his own sentence when it is not, Lem's line and, when
the criteria are asked again, his note inside its block, and its Yes and No;
the read's one line in plain words, and under it the code check's one line (`code_check.py`); the
criteria as written, each change of his marked in place (`criteria_marks.py`), each line that would
open a block of the Inbox changed (`model/criteria/unblocked.py`); what the shape left out or took
as given, under its heading; the session's cards (`criteria_cards.py`); and last the closed
folds, his directions, what the test readers said and what the code check found
(`docs/plans/2026-12-09-lem-proposes-the-split.md`, criteria 9 and 10). The question
carries no `Recommended:` line: the yes is his to give, and Lem guesses none for him.

A line, the fast track's one criterion, stays a line: the criteria and the question, with no
card and no fold (criterion 11); inside the question it holds only the line that says why the
request is not his own sentence, when it is not.
"""

from lem.model.asks.cards_sections import LEFT_OUT
from lem.model.asks.criteria_text import question_of
from lem.model.criteria.unblocked import unblocked
from lem.records.base import Frozen

DIRECTIONS = "The owner's directions"
READERS = "What the test readers said"
CODE_CHECK = "What the code check found"


class Page(Frozen, frozen=True, kw_only=True):
    """The parts of the criteria's page beside the criteria, each None when there is none:
    what stands inside the question, the read's line, the code check's line, the items of
    "Left out / taken as given", the session's cards as shown, and the bodies of the three
    folds."""

    inside: str | None = None
    read: str | None = None
    verdict: str | None = None
    left_out: str | None = None
    cards: str | None = None
    directions: str | None = None
    readers: str | None = None
    code_check: str | None = None


def question_block(slug: str, inside: str | None) -> str:
    """The question with Yes and No, and `inside` under its first line."""
    lines = [":::question", question_of(slug), ""]
    if inside:
        lines.extend((inside, ""))
    lines.extend(("- [ ] Yes", "- [ ] No", ":::"))
    return "\n".join(lines)


def fold(title: str, body: str | None) -> str | None:
    """`body` in a closed fold titled `title`, or None with no body."""
    if body is None or not body.strip():
        return None
    inner = body.strip("\n")
    return f"<details>\n<summary>{title}</summary>\n\n{inner}\n\n</details>"


def headed(title: str, body: str | None) -> str | None:
    """`body` under the heading `title`, or None with no body."""
    if body is None or not body.strip():
        return None
    inner = body.strip("\n")
    return f"## {title}\n\n{inner}"


def text_of(slug: str, criteria: str, page: Page | None = None) -> str:
    """The ask's Markdown: its heading, the question, the read's line and the code check's,
    the criteria `criteria` as the page shows them, what was left out or taken as given, the
    cards and the folds of `page`; a line holds its heading, its criteria and the question,
    with only the line of why inside it, when `page` gives one."""
    shown = page or Page()
    parts = (
        f"# The criteria of {slug}",
        question_block(slug, shown.inside),
        shown.read,
        shown.verdict,
        unblocked(criteria).rstrip("\n"),
        headed(LEFT_OUT, shown.left_out),
        shown.cards,
        fold(DIRECTIONS, shown.directions),
        fold(READERS, shown.readers),
        fold(CODE_CHECK, shown.code_check),
    )
    said = "\n\n".join(part for part in parts if part)
    return f"{said}\n"
