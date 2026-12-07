"""A change of a criterion during the build, as one line of the pull request's text
(`main:land.change_line`): what it was and is, why and the decision that led to it, who, and
the approval of the owner's that took it over.

A change of the owner's help on a breaker waits for his Yes or No on it
(`model/asks/change_ask.py`): while his answer is not on record, its line says that he has not
confirmed it; a change and the change back that his No recorded are one line that says the
criterion did not change (`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`,
criterion 9 and decision 25)."""

from typing import TYPE_CHECKING

from lem.model.asks import change_back
from lem.model.landing.green_words import change_why, reason, taken_over
from lem.records.decisions import CriterionChanged

if TYPE_CHECKING:
    from lem.records.record import Record

UNCONFIRMED = " The owner has not confirmed it: his Yes or No on it waits."


def flat(text: str | None) -> str:
    """A criterion's text in one line: a criterion with a case is its sentence and its
    steps, one to a line."""
    return " ".join((text or "").split())


def said_of(change: CriterionChanged) -> str:
    """What a change did: what the criterion was and is."""
    was, now = flat(change.was), flat(change.now)
    if change.how == "added":
        return f'added, "{now}"'
    if change.how == "removed":
        return f'removed, was "{was}"'
    return f'was "{was}", now "{now}"'


def who_of(record: Record, change: CriterionChanged) -> str:
    """Who changed the criterion when no decision did, and the approval of his that took
    the change over."""
    who = ""
    if change.decision is None:
        who = (
            " By the lead."
            if change.by == "lead"
            else f" By the personas: {change.said}"
        )
    later = taken_over(record, change)
    return (
        f"{who} Approved by the owner afterwards (approval {later})." if later else who
    )


def change_line(record: Record, change: CriterionChanged) -> str:
    """One change of a criterion: what it was and is, why, who, and the approval of his
    that took it over."""
    said, who = said_of(change), who_of(record, change)
    why = reason(change_why(record, change))
    return f"- criterion {change.criterion}: {said}. {why}.{who}"


def undone_line(change: CriterionChanged, back: CriterionChanged) -> str:
    """A change and its change back as the one line that says the criterion did not change."""
    now = "removed" if change.how == "removed" else f'"{flat(change.now)}"'
    return (
        f"- criterion {change.criterion}: no change. It was changed to {now} (decision "
        f"{change.decision}), and changed back on the owner's No ({back.why})."
    )


def one_line(record: Record, change: CriterionChanged) -> str:
    """The line of a change that nothing recorded back, marked when he has not confirmed it."""
    line = change_line(record, change)
    return (
        f"{line}{UNCONFIRMED}" if change_back.unconfirmed(record.task, change) else line
    )


def lines(record: Record) -> tuple[str, ...]:
    """The line of each change of a criterion, in the order of the record: a change and its
    change back as one line, and a change he has not confirmed marked so."""
    changes = tuple(
        one for one in record.task.decisions if isinstance(one, CriterionChanged)
    )
    backs = change_back.backs_of(changes)
    undoing = {back.id for back in backs.values()}
    return tuple(
        undone_line(change, backs[change.id])
        if change.id in backs
        else one_line(record, change)
        for change in changes
        if change.id not in undoing
    )
