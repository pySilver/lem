"""The explainer page of a pull request (criteria 4 and 10 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): what his merge question says of the page
when it goes, and why `lem land explainer` owes no builder for the merge read of a pull request
that is already open.

Each proposal has its page and its picture before it goes (`explainer_row.py`), so the page is
there when the merge is his, whatever the reason of the call (a careful change, a change that is
not green, `branch.land = "owner"`, his "I review this one", the merge agent's call). No setting
turns it off: an old `branch.explainer = false` still loads, and nothing but `lem doctor`'s row
of it reads it (`cli/doctor/old_settings.py`). His merge question goes at once with the page that
exists: the saved page first, whatever the skill's state now; with no page, a `Missing:` line with
why: given up, the skill not installed, or a pull request opened by Lem 0.4.26, before a page came
with each proposal. A page made after the send changes no `Wait`, so the question that went is never
withdrawn for it, and the page stays in the task's folder.
"""

from lem.records.base import Frozen
from lem.records.landing.explainer import Page

WHAT = "the explainer page"
FOLDER = "explainer"
PAGE = "explainer.html"
PICTURE = "explainer.png"
RECORD = "explainer.json"
# The lines and the notes the page was made from, kept beside it (`app/landing/explainer_kept.py`).
LINES = "lines.md"
NOTES = "notes.md"
NOT_INSTALLED = (
    "the skill plannotator-visual-explainer is not installed for Claude Code; "
    "run lem doctor"
)
GIVEN_UP = "its builder gave it up"
OPENED_BEFORE = (
    "the pull request was opened by Lem 0.4.26, before a page came with each proposal; "
    "its next proposal takes one"
)


class Facts(Frozen, frozen=True, kw_only=True):
    """What decides the page of one merge that is his: whether the skill is where Claude Code
    reads it, and the builder's end for the read's tip."""

    skill: bool
    page: Page | None = None


class Said(Frozen, frozen=True, kw_only=True):
    """What the message says of the page: attach it (`made`), a `Missing:` line with `why`, or
    nothing (`OFF`, for a row that is no merge question of his)."""

    made: bool = False
    why: str | None = None


OFF = Said()


def said(facts: Facts) -> Said:
    """What the message says of the page when it goes: the saved page first, then why there is
    none."""
    if facts.page is not None:
        return ended(facts.page)
    if not facts.skill:
        return Said(why=NOT_INSTALLED)
    return Said(why=OPENED_BEFORE)


def ended(page: Page) -> Said:
    """The page its builder made, or why it gave the page up."""
    if page.made:
        return Said(made=True)
    return Said(why=page.why or GIVEN_UP)


def unowed(facts: Facts, tip: str) -> str | None:
    """Why no builder is owed for the page of `tip` of an open pull request now, or None when
    one is."""
    if facts.page is not None:
        return ended_why(ended(facts.page), tip)
    if not facts.skill:
        return NOT_INSTALLED
    return None


def ended_why(end: Said, tip: str) -> str:
    """Why the builder's end of the page of `tip` owes no builder."""
    if end.made:
        return f"the page of {tip} is made"
    return f"the page of {tip} was given up: {end.why}"
