"""The end of the pull request's decision and its results, on either track
(`docs/plans/2026-12-07-explainer-at-each-approval.md`, criterion 5 and task 5): what the owner
does, by who merges the proposal (`Proposed.who_acts`), then at most five lines of results, each
the short form of a line the fold of the checks of the proposal's details holds whole
(`pr_text.details`): the checks' last word, the criteria's tests, the newest review, the bar and
the size. The bar's line counts its places: the reason of each one the review does not hold is at
the head already (`pr_head.verdict`)."""

from typing import TYPE_CHECKING

from lem.app.landing import pr_checks, pr_notes, pr_reviews, pr_tests
from lem.app.landing.pr_inputs import Block
from lem.model.landing import bar
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Lines
    from lem.model.landing.propose import Proposal
    from lem.records.landing.checks import Checked
    from lem.records.record import Record

OWNER_MERGES = (
    "**What the owner does:** the merge is the owner's. The merge agent reads the change "
    "first, then the owner gets his merge question."
)
AGENT_MERGES = (
    "**What the owner does:** nothing. The merge agent merges it when its read finds it "
    "right, and calls the owner only for what it finds."
)
LEAD = "**Results:**"
NO_CHECKS = "- the checks: none is on record"
NO_REVIEW = "- the review: none is on record"
LOWERED = "- the bar is lowered in {0}"


def owner_does(proposal: Proposal) -> Block:
    """What the owner does now, by who merges the proposal."""
    his = proposal.proposed.who_acts == "owner"
    return Block(lines=(OWNER_MERGES if his else AGENT_MERGES,))


def checks_line(checked: Checked | None) -> str:
    """The checks: the one command with what it returned, or how many ran and the last."""
    outcomes = checked.outcomes if checked else ()
    if not outcomes:
        return NO_CHECKS
    last = pr_checks.command_line(outcomes[-1])
    if len(outcomes) == 1:
        return last
    return (
        f"- the checks: {len(outcomes)} commands; the last: {last.removeprefix('- ')}"
    )


def review_line(landing: Landing, fixed: str) -> str:
    """The newest review, as the line of the checks gives it, with no profile under it."""
    if not landing.reviews:
        return NO_REVIEW
    newest = landing.reviews[-1]
    return pr_reviews.review_line(newest, landing, fixed, full=False)[0]


def bar_line(landing: Landing) -> str:
    """The bar, in one line: the line of the checks, or how many places lowered it."""
    found = bar.listed(landing)
    if not found:
        return pr_checks.lowered_lines(landing)[0]
    places = "one place" if len(found) == 1 else f"{len(found)} places"
    return LOWERED.format(places)


def block(record: Record, proposal: Proposal) -> Block:
    """The results, at most five lines under their lead."""
    landing = record.landing or Landing()
    fixed = pr_notes.fixed(proposal.notes)
    shown: Lines = (
        checks_line(landing.checked),
        pr_tests.criteria_line(record),
        review_line(landing, fixed),
        bar_line(landing),
        pr_checks.size(landing.checked),
    )
    return Block(lines=(LEAD, "", *shown))
