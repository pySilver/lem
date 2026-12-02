"""A pick by time: by the owner's settings (`[auto_pick]` of his home file, off at the start),
the card's own waiter takes the recommended option of a card that waits for him, and the task
goes on. His words of 2026-12-01 (the note to I3 of the interview): "an option to allow
automatically approve recommended option and continue work", when "I should be really away
from both Plannotator and Agterm discussions (no messages from me during some period of time)".

A card may be taken only when its asker said how a later "no" of his undoes what the task does
next (`undo`), and not that it destroys something while the build runs (`irreversible`; his
J2); when it was asked with its whole picture past his own yes, not one approved without him;
while no breaker stops the task and it still takes the card's answer; and before the task is
proposed, so that no merge passes a pick. It is taken when it waited the rule's minutes since
the later of its asking and the moment his settings file was last written, and when he was quiet
as long: no message of his on record (`heard`) and no input in agterm in that time. Unknown is
not quiet. The test switch (`while_active`) takes it whatever he does, and keeps the rest.
The record of a pick is `picked.py`.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

from lem.model.owner import after_yes, answer_wait
from lem.records.base import Frozen
from lem.records.holds import BreakerHold

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.questions import Question
    from lem.records.record import Record

MINUTE = timedelta(minutes=1)


class Rule(Frozen, frozen=True, kw_only=True):
    """The owner's rule: after how many minutes a card is taken (None: never), and whether it
    is taken while he is active."""

    minutes: int | None = None
    while_active: bool = False


def takeable(record: Record, asked: Question) -> bool:
    """Whether the card could be taken at all: an open card asked with its whole picture past
    his yes, whose asker said how a later "no" undoes its next step, of a task that may go on
    without him now (`open_to`)."""
    card = asked.topic == "card" and asked.answer is None
    marked = asked.undo is not None and asked.irreversible is None
    whole = asked.meanwhile is not None
    return card and marked and whole and open_to(record, asked)


def open_to(record: Record, asked: Question) -> bool:
    """Whether the task is past his own yes (`after_yes.his_yes`), no breaker stops it, it
    still takes the card's answer (not ended, parked or held for a release), and it is not
    proposed: a card of a task in its landing waits for him, so no merge passes a pick."""
    task = record.task
    stopped = isinstance(task.hold, BreakerHold)
    closed = answer_wait.why_closed(task, asked) is not None
    return after_yes.his_yes(task) and not (
        stopped or closed or after_yes.proposed(record)
    )


def line(rule: Rule, record: Record, asked: Question) -> str | None:
    """The one line of the card's row while the rule is on: that Lem takes the recommended
    option, and after how long, or that only the owner answers this card; None with the rule
    off and for a card that no pick takes."""
    open_card = asked.meanwhile is not None and open_to(record, asked)
    if rule.minutes is None or asked.answer is not None or not open_card:
        return None
    if asked.undo is None or asked.irreversible:
        reason = after_yes.plain(
            asked.irreversible or "its asker did not say how to undo it"
        )
        return f"Only the owner answers this question, whatever the settings say: {reason}."
    after = minutes(rule.minutes)
    if rule.while_active:
        return (
            f"With no answer, Lem takes the recommended option after {after}, also while "
            "the owner is active."
        )
    return (
        f"With no answer, Lem takes the recommended option after {after} with no message "
        "and no input from the owner."
    )


def due(
    rule: Rule, record: Record, asked: Question, since: Moment, now: Moment
) -> bool:
    """Whether the card has waited the rule's minutes since the later of its asking and
    `since`, the moment the owner's settings were last written, and may be taken."""
    if rule.minutes is None or not takeable(record, asked):
        return False
    return now - max(asked.asked, since) >= rule.minutes * MINUTE


def quiet(
    rule: Rule, heard: Moment | None, idle: timedelta | None, now: Moment
) -> bool:
    """Whether the owner was quiet for the rule's minutes: his last message on record
    (`heard`) and his last input in agterm (`idle` ago) both that long ago. None of either is
    unknown, and unknown is not quiet. The test switch takes the card whatever he does."""
    if rule.while_active:
        return True
    if rule.minutes is None or heard is None or idle is None:
        return False
    span = rule.minutes * MINUTE
    return now - heard >= span and idle >= span


def minutes(count: int) -> str:
    """A count of minutes in words: "1 minute", "30 minutes"."""
    return f"{count} minute" if count == 1 else f"{count} minutes"
