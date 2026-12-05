"""The fast track's criterion in the pull request's text (`main:land.small_text`): the track
and why, who approved it when it was not the owner, the criterion with what its tests gave, and
each change of it during the build."""

from typing import TYPE_CHECKING

from lem.app.landing import (
    pr_checks,
    pr_closing,
    pr_decisions,
    pr_notes,
    pr_reviews,
)
from lem.app.landing.pr_changes import change_line
from lem.app.landing.pr_criteria import NO_REASON, criterion_lines
from lem.app.landing.pr_inputs import Block, Lines, block
from lem.model.landing.green_words import reason
from lem.records.decisions import CriterionChanged
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.decisions.experts import OneLab
    from lem.model.landing.propose import Proposal
    from lem.model.landing.propose_facts import Facts
    from lem.records.record import Record

UNREAD = "the personas did not read it."


def why_alone(record: Record) -> str:
    """Why Lem approved the criterion without the owner: the night opened the task, or it ran
    without him by his word or his "busy", the one way a task of the day is approved without
    him, also when someone else wrote its request (`model/criteria/alone_approval.py`)."""
    if record.task.night:
        return "the night opened the task"
    return "the task ran without the owner"


def approved_by(record: Record) -> str:
    """Who approved the criterion when it was not the owner, and that no persona read it when
    no read of theirs ended on the very criterion approved (its digest)."""
    criteria = record.task.criteria
    newest = criteria.approvals[-1] if criteria.approvals else None
    if newest is None or newest.by not in {"lem", "alone"}:
        return ""
    day = newest.at.date().isoformat()
    read = any(
        one.ended is not None and one.digest == newest.digest for one in criteria.reads
    )
    unread = "." if read else f"; {UNREAD}"
    if newest.by == "lem":
        return f" Lem approved it in the owner's name on {day}{unread}"
    return f" Lem approved it on {day} without the owner ({why_alone(record)}){unread}"


def criterion(record: Record) -> tuple[Block, ...]:
    """The fast track's criterion block."""
    task = record.task
    why = reason(task.criteria.why or NO_REASON)
    found = tuple(
        line for one in task.criteria.criteria for line in criterion_lines(record, one)
    )
    changes = tuple(
        change_line(record, change)
        for change in task.decisions
        if isinstance(change, CriterionChanged)
    )
    track = f"The fast track, because {why}.{approved_by(record)}"
    return (
        Block(
            heading="## The acceptance criterion", lines=(track, "", *found, *changes)
        ),
    )


def checks(record: Record, proposal: Proposal, facts: Facts) -> Lines:
    """The fast track's checks: each command, the cause, the bar, each review, each
    stand-in and the careful call."""
    landing = record.landing or Landing()
    reviews = pr_reviews.lines(landing, pr_notes.fixed(proposal.notes), full=False)
    closing = pr_closing.lines(record, facts, proposal.careful, full=False)
    return (
        *pr_checks.commands(landing.checked),
        *pr_checks.cause(record, before=False),
        *pr_checks.lowered_lines(landing),
        *reviews,
        *closing,
    )


def blocks(
    record: Record, proposal: Proposal, facts: Facts, one_lab: OneLab
) -> tuple[Block, ...]:
    """The blocks of the fast track after the request: its criterion, its checks, its
    decisions when it has any, and the notes."""
    return (
        *criterion(record),
        Block(heading="## Checks", lines=checks(record, proposal, facts)),
        *block("## Decisions", pr_decisions.lines(record, one_lab)),
        *pr_notes.tail(record, proposal.notes, facts),
    )
