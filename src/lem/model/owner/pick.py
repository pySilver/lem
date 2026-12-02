"""A pick by time: by the owner's settings (`[auto_pick]` of his home file, off at the start),
Lem takes the recommended option of a card that waits for him, and the task goes on. His words
of 2026-12-01 (the note to I3 of the interview): "an option to allow automatically approve
recommended option and continue work", when "I should be really away from both Plannotator and
Agterm discussions (no messages from me during some period of time)".

A card is taken only past his yes, when its question keeps the line of what waits (it was asked
with its whole picture, so it has one recommended option), when its asker did not mark that its
next step destroys something while the build runs (`irreversible`; his J2), when it waited the
rule's minutes, and when no message of his came in that time, or the test switch
(`while_active`) says to take it all the same. A breaker, a hold and a card of the interview are
no such card. Its row says the rule before it happens, in one line that stays true. The record
of a pick is `picked.py`.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

from lem.model.owner import after_yes, answer_wait
from lem.records.base import Frozen
from lem.records.holds import BreakerHold

if TYPE_CHECKING:
    from collections.abc import Collection

    from lem.records.base import Moment
    from lem.records.questions import Question
    from lem.records.task import Task

MINUTE = timedelta(minutes=1)


class Rule(Frozen, frozen=True, kw_only=True):
    """The owner's rule: after how many minutes a card is taken (None: never), and whether it
    is taken while he writes elsewhere."""

    minutes: int | None = None
    while_active: bool = False


def takeable(task: Task, asked: Question) -> bool:
    """Whether the card could be taken at all: an open card asked with its whole picture, of
    a task that takes its answer now (`goes_on`)."""
    whole = asked.meanwhile is not None
    return (
        asked.topic == "card"
        and asked.answer is None
        and whole
        and goes_on(task, asked)
    )


def goes_on(task: Task, asked: Question) -> bool:
    """Whether the task is past the owner's yes, no breaker stops it, and it still takes the
    card's answer (not ended, parked or held for a release)."""
    stopped = isinstance(task.hold, BreakerHold)
    closed = answer_wait.why_closed(task, asked) is not None
    return after_yes.after_yes(task) and not stopped and not closed


def line(rule: Rule, task: Task, asked: Question) -> str | None:
    """The one line of the card's row while the rule is on: that Lem takes the recommended
    option, and after how long, or that only the owner answers this card; None with the rule
    off and for a card no pick takes."""
    if rule.minutes is None or not takeable(task, asked):
        return None
    if asked.irreversible:
        reason = after_yes.plain(asked.irreversible)
        return f"Only the owner answers this question, whatever the settings say: {reason}."
    after = minutes(rule.minutes)
    if rule.while_active:
        return (
            f"With no answer, Lem takes the recommended option after {after}, also while "
            "the owner writes elsewhere."
        )
    return (
        f"With no answer, Lem takes the recommended option after {after} with no message "
        "from the owner."
    )


def due(
    rule: Rule, task: Task, asked: Question, heard: Moment | None, now: Moment
) -> bool:
    """Whether the card is taken now: the rule names its minutes, the card may be taken, it
    waited that long, and no message of the owner came in that time (`heard`, his last one,
    None when none is on record), unless the rule takes it while he writes elsewhere."""
    if rule.minutes is None or asked.irreversible or not takeable(task, asked):
        return False
    span = rule.minutes * MINUTE
    if now - asked.asked < span:
        return False
    quiet = heard is None or now - heard >= span
    return rule.while_active or quiet


def first(
    rule: Rule,
    task: Task,
    cards: Collection[str | None],
    heard: Moment | None,
    now: Moment,
) -> Question | None:
    """The oldest of the task's cards `cards` (their questions' ids) that is taken now; one at a
    time, as the task's session goes on after each."""
    found = (
        asked
        for asked in task.questions
        if asked.id in cards and due(rule, task, asked, heard, now)
    )
    return min(found, key=lambda asked: asked.asked, default=None)


def minutes(count: int) -> str:
    """A count of minutes in words: "1 minute", "30 minutes"."""
    return f"{count} minute" if count == 1 else f"{count} minutes"
