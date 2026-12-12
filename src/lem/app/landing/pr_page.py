"""The line of the pull request's text on its merge page after a clean rebase
(`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`, task 3, criteria 2 and 4), at
the end of its head, near the top.

The page record of the proposed tip (`Facts.merge_page`, `records/landing/explainer.Page`) says
which of two lines the text gets, or none:

- a copy of the page of the tip proposed before, which stood through a clean rebase
  (`copied_from`): the page was made for the tip a builder first made it for (`Page.first`) and
  still holds for the tip now, because moving the change onto the new base had no conflict and
  left every file the same as replaying the tip proposed before gives;
- a page a builder made after a clean rebase, whose record keeps why the page proposed before did
  not stand (`fresh`, with `fresh_part` for the part of the lines that differs): the page is new,
  and why, in the words of `CAUSES` and `PARTS`.

A page with neither key (a builder's page after no proposal or after a rebase that changed the
change, and each page of Lem 0.4.31) gets no line. A cause or a part that this release does not
know is named by its key, so a newer release's record still gives a line.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing import explainer_given
from lem.app.landing.pr_inputs import Block, block
from lem.model.landing.propose_runs import SHORT

if TYPE_CHECKING:
    from lem.records.landing.explainer import Page

STANDS = (
    "**The explainer page stands.** It was made for `{made}` and still holds for `{tip}`: "
    "moving the change onto the new base had no conflict and left every file the same as "
    "replaying {source} onto it gives."
)
SAME = "`{0}`"
BEFORE = "`{0}`, the commit proposed before,"
FRESH = (
    "**The explainer page is new.** Moving the change onto the new base had no conflict and "
    "left every file the same, but the page of the commit proposed before did not hold for "
    "`{tip}`, because {why}."
)
CAUSES = MappingProxyType(
    {
        "files": "the change's diff from its base is not the diff that page was made from",
        "review": "a review of the change ran after that page was made",
        "no-lines": "Lem kept no copy of what that page tells",
        "lines": "something that page tells would now read differently",
        "notes": "the notes of the pull request changed",
        "look": (
            "the owner looked at an earlier page, and a page after his look opens with what "
            "changed since it"
        ),
    }
)
PARTS = MappingProxyType(
    {
        explainer_given.VERDICT: "the verdict changed",
        explainer_given.CHECKS: "the checks line changed",
        explainer_given.CRITERIA: "a criterion's proof changed",
        explainer_given.DECISIONS: "a decision taken for the owner changed",
        explainer_given.HIS: "a decision the owner took changed",
        explainer_given.OPEN: "a reason it is not green changed",
    }
)


def why_of(page: Page) -> str:
    """Why the page proposed before did not stand, by the cause and the part the page record
    `page` keeps, in the owner's words."""
    cause = page.fresh or ""
    if cause == "lines" and page.fresh_part:
        return PARTS.get(
            page.fresh_part, f"the part {page.fresh_part!r} of what it tells changed"
        )
    return CAUSES.get(cause, f"of the cause {cause!r}")


def line_of(page: Page) -> str | None:
    """The line on the page record `page` of the proposed tip, or None."""
    tip = page.tip[:SHORT]
    if page.copied_from:
        made = page.first()[:SHORT]
        copied = page.copied_from[:SHORT]
        source = SAME if copied == made else BEFORE
        return STANDS.format(made=made, tip=tip, source=source.format(copied))
    if page.fresh:
        return FRESH.format(tip=tip, why=why_of(page))
    return None


def block_of(page: Page | None) -> tuple[Block, ...]:
    """The block of the line on the merge page of the proposed tip, or none."""
    found = None if page is None else line_of(page)
    return block(None, (found,) if found else ())
