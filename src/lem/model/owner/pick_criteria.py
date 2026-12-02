"""A pick by time of the criteria page: by the owner's rule of a pick by time (`pick.Rule`), the
page's own waiter approves the criteria that wait for his yes without him, as a night's task
approves its own (`ApprovedBy` "alone"), so that the pull request is not green and its merge
is his. His words of 2026-12-01 (the note to I3 of the interview): "I should be really away from
both Plannotator and Agterm discussions (no messages from me during some period of time)".

Which card is that page is `criteria_page.py`. The minutes and the quiet are the card's
(`pick.py`). The criteria's row says the rule in one line while their page waits in the task's
live session.
"""

from typing import TYPE_CHECKING

from lem.model.owner import criteria_page, pick, picked

if TYPE_CHECKING:
    from lem.model.owner.looks import Look
    from lem.records.approvals import Approval
    from lem.records.base import Moment
    from lem.records.questions import Answer, Question
    from lem.records.record import Record
    from lem.records.task import Task


def line(look: Look) -> str | None:
    """The one line of the criteria's row while the rule is on and their page, the newest
    open card of the task's live session, may be taken: that Lem approves them without the
    owner, after how long, and what that makes of the merge; None with the rule off and for a
    page no pick takes."""
    rule, newest = look.pick, criteria_page.shown(look)
    if rule.minutes is None or newest is None:
        return None
    if not criteria_page.page(look.record, newest):
        return None
    who = (
        "also while the owner is active"
        if rule.while_active
        else "with no message and no input from the owner"
    )
    return (
        "With no answer, Lem approves the criteria without the owner after "
        f"{pick.minutes(rule.minutes)}, {who}: the pull request is then not green, and its "
        "merge is the owner's."
    )


def due(
    rule: pick.Rule, record: Record, asked: Question, since: Moment, now: Moment
) -> bool:
    """Whether the criteria page `asked` has waited the rule's minutes since the later of its
    asking and `since`, the moment the owner's settings were last written, and may be
    approved."""
    if rule.minutes is None or not criteria_page.page(record, asked):
        return False
    return now - max(asked.asked, since) >= rule.minutes * pick.MINUTE


def approval_of(task: Task, answer: Answer) -> Approval | None:
    """The approval without him that a pick by time made in the write that closed the page
    with `answer`: the one of the same moment."""
    alone = (one for one in task.criteria.approvals if one.by == "alone")
    return next((one for one in alone if one.at == answer.at), None)


def said(approval: Approval, asked: Question) -> str:
    """The one line of the approval by time: when, and after how long."""
    stamp = approval.at.strftime(picked.STAMP)
    count = int((approval.at - asked.asked) / pick.MINUTE)
    return (
        f"Lem approved the criteria without the owner at {stamp} (approval "
        f"{approval.number}): their page waited {pick.minutes(count)} with no answer of the "
        "owner. The pull request is not green for it, and its merge is the owner's."
    )
