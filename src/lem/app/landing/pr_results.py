"""The end of the pull request's decision and its results, on either track
(`docs/plans/2026-12-07-explainer-at-each-approval.md`, criterion 5 and task 5): what the owner
does, by who merges the proposal (`Proposed.who_acts`), and the line on the merge page after a
clean rebase or a builder's repair of a conflict (`pr_page.py`), then at most five lines of
results, each the short form of a line the fold of the checks of the proposal's details holds whole
(`pr_text.details`): the checks, by the result of their newest run and the tip it ran on
(`model/landing/checks_result.py`), with the reason of a refusal and each failed command with its
exit, else the command that passed or each command's name when more than one did, and under it
the last line of each failed command, else of the last command, whole in a closed fold
(`model/landing/checks_fold.py`, `docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`,
criteria 5 and 9); the criteria's tests, the newest review (with the round that read the
owner's newest repair at the merge call, when that is another round), the bar and the size. The
bar's line counts its places: the reason of each one the review does not hold is at the head
already (`pr_head.verdict`)."""

from typing import TYPE_CHECKING

from lem.app.landing import pr_checks, pr_front, pr_notes, pr_page, pr_reviews, pr_tests
from lem.app.landing.pr_inputs import Block
from lem.model.landing import bar, checks_fold, checks_result
from lem.model.landing.propose_runs import SHORT
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Lines
    from lem.model.landing.propose import Proposal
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
ON = " on `{0}`"
PASSED = "{0} commands passed, {1}"
RAN = "{0} commands ran, {1}"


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


def checks_line(newest: checks_result.RunResult | None) -> Lines:
    """The checks by the result of their newest run, on the tip it ran on, with the reason of
    a refusal and what its commands gave (`ran_words`); then, in the line's list item, the last
    line of each failed command, else of the last command, each whole in a closed fold."""
    if newest is None:
        return (NO_CHECKS,)
    head = checks_result.HEADS[newest.outcome].replace("The ", "the ", 1)
    tip = ON.format(newest.tip[:SHORT]) if newest.tip else ""
    parts = (newest.reason, ran_words(newest))
    line = checks_fold.sentence(f"- {head}{tip}", parts)
    shown = newest.failed or newest.commands[-1:]
    return (line, *checks_fold.folds(shown))


def ran_words(newest: checks_result.RunResult) -> str:
    """What the commands of the run `newest` gave: each failed one with its exit, after how
    many ran when more than one did; else the one that passed, or how many passed and each by
    its name."""
    commands = newest.commands
    if not commands:
        return ""
    failed = newest.failed
    if failed:
        listed = checks_fold.failures(failed)
        if len(commands) == 1:
            return listed
        return RAN.format(len(commands), listed)
    if len(commands) == 1:
        return f"`{commands[0].command}` passed"
    return PASSED.format(len(commands), names_of(commands))


def names_of(commands: tuple[checks_result.Ran, ...]) -> str:
    """Each command of `commands` by its name, in the order they ran."""
    return ", ".join(f"`{found.command}`" for found in commands)


def review_line(landing: Landing, fixed: str) -> str:
    """The newest review, as the line of the checks gives it, with no profile under it; and
    while a repair of the owner's at the merge call is on record, in the same line, the round
    that read his newest repair when that is another review, so that the results keep their
    five lines."""
    if not landing.reviews:
        return NO_REVIEW
    newest = landing.reviews[-1]
    line = pr_reviews.review_line(newest, landing, fixed, full=False)[0]
    repaired = pr_reviews.newest_repair_line(landing, fixed)
    if repaired is None or pr_reviews.read_repair(newest, landing) is not None:
        return line
    return f"{line}. {repaired}"


def bar_line(landing: Landing) -> str:
    """The bar, in one line: the line of the checks, or how many places lowered it."""
    found = bar.listed(landing)
    if not found:
        return pr_checks.lowered_lines(landing)[0]
    places = "one place" if len(found) == 1 else f"{len(found)} places"
    return LOWERED.format(places)


def block(record: Record, proposal: Proposal) -> Block:
    """The results, at most five lines under their lead, and the folds of the checks' last
    lines in the list item of the checks."""
    landing = record.landing or Landing()
    fixed = pr_notes.fixed(proposal.notes)
    shown: Lines = (
        *checks_line(checks_result.of(record)),
        pr_tests.criteria_line(record),
        review_line(landing, fixed),
        bar_line(landing),
        pr_checks.size(landing.checked),
    )
    return Block(lines=(LEAD, "", *shown))
