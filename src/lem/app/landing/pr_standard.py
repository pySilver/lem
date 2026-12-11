"""The standard track's part of the proposal's details after the request (`pr_text.details`,
`main:land.pr_text`), which the body of the pull request does not hold, each in a closed fold
(`pr_folds.py`): the criteria and their changes, the checks from each command to the careful
call, the decisions taken without a person and the owner's, each with its story, and the notes
with what was seen outside the change."""

from typing import TYPE_CHECKING

from lem.app.landing import (
    pr_checks,
    pr_closing,
    pr_criteria,
    pr_folds,
    pr_notes,
    pr_reviews,
    pr_tests,
)
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Block, Lines
    from lem.model.decisions.experts import OneLab
    from lem.model.landing.propose import Proposal
    from lem.model.landing.propose_facts import Facts
    from lem.records.record import Record


def checks(record: Record, proposal: Proposal, facts: Facts) -> Lines:
    """The checks of the standard track, from each command to the careful call."""
    landing = record.landing or Landing()
    measured = (
        *pr_checks.lowered_lines(landing),
        pr_checks.size(landing.checked),
    )
    fixed = pr_notes.fixed(proposal.notes)
    reviews = pr_reviews.lines(landing, fixed, full=True)
    closing = pr_closing.lines(record, facts, proposal.careful, full=True)
    return (*pr_tests.first(record), *measured, *reviews, *closing)


def blocks(
    record: Record, proposal: Proposal, facts: Facts, one_lab: OneLab
) -> tuple[Block, ...]:
    """The folds of the standard track after the request."""
    noted, rest = pr_folds.parted(proposal.notes)
    notes = pr_notes.standard(record, rest, facts)
    return (
        pr_criteria.full(record),
        pr_folds.fold(pr_folds.CHECKS, checks(record, proposal, facts)),
        *pr_folds.blocks(record, one_lab, noted),
        *((pr_folds.fold(pr_folds.NOTES, notes),) if notes else ()),
    )
