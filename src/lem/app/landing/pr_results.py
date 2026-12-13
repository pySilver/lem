"""The end of the pull request's decision and its results, on either track
(`docs/plans/2026-12-07-explainer-at-each-approval.md`, criterion 5 and task 5): what the owner
does, by who merges the proposal (`Proposed.who_acts`), and the line on the merge page after a
clean rebase or a builder's repair of a conflict (`pr_page.py`), then at most five lines of
results, each the short form of a line the fold of the checks of the proposal's details holds whole
(`pr_text.details`): the checks on the tip they ran on, by their last word, or by each command's
name when each of more than one passed; the criteria's tests, the newest review, the bar and the
size. The bar's line counts its places: the reason of each one the review does not hold is at the
head already (`pr_head.verdict`)."""

from typing import TYPE_CHECKING

from lem.app.landing import pr_checks, pr_front, pr_notes, pr_page, pr_reviews, pr_tests
from lem.app.landing.pr_inputs import Block
from lem.model.landing import bar
from lem.model.landing.propose_runs import SHORT
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Lines
    from lem.model.landing.propose import Proposal
    from lem.records.landing.checks import Checked, Outcome
    from lem.records.landing.explainer import Page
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
ON = "on `{0}`"
ONE = "- the check {0}, {1}"
PASSED = "- the checks {0}: {1} commands passed, {2}; the last: {3}"
MANY = "- the checks {0}: {1} commands; the last: {2}"


def owner_does(proposal: Proposal) -> Block:
    """What the owner does now, by who merges the proposal: nothing when Lem's server merges it
    under his merge that stands or the merge agent's carried clearance, with no new read and
    no question (`pr_front.served`)."""
    served = pr_front.served(proposal)
    if served is not None:
        return served
    his = proposal.proposed.who_acts == "owner"
    return Block(lines=(OWNER_MERGES if his else AGENT_MERGES,))


def decision_end(proposal: Proposal, page: Page | None) -> tuple[Block, ...]:
    """The end of the decision: what the owner does, then the line on the merge page `page` of
    the proposed tip when a clean rebase or a builder's repair of a conflict came before it."""
    return (owner_does(proposal), *pr_page.block_of(page))


def checks_line(checked: Checked | None) -> str:
    """The checks on the tip they ran on: the one command with what it returned; when each of
    more passed, each command by its name and what the last returned; else how many ran and
    the last."""
    if checked is None or not checked.outcomes:
        return NO_CHECKS
    outcomes = checked.outcomes
    on = ON.format(checked.tip[:SHORT])
    last = pr_checks.command_line(outcomes[-1]).removeprefix("- ")
    if len(outcomes) == 1:
        return ONE.format(on, last.removeprefix("check, "))
    count = len(outcomes)
    if all(found.passed for found in outcomes):
        names = names_of(outcomes)
        return PASSED.format(on, count, names, said_of(outcomes[-1]))
    return MANY.format(on, count, last)


def names_of(outcomes: tuple[Outcome, ...]) -> str:
    """Each command of `outcomes` by its name, in the order they ran."""
    return ", ".join(f"`{found.command}`" for found in outcomes)


def said_of(outcome: Outcome) -> str:
    """What the command of `outcome` returned last, or its exit when it printed nothing."""
    return outcome.last or f"exit {outcome.exit}"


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
