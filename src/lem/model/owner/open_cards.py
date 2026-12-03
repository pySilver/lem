"""The rows of the open cards of a task's live session, each with the line of what waits for
its answer and the line of the owner's rule of a pick by time.

A card that asks his yes to the criteria is no second row beside the criteria's own: while that
row shows, the card's row does not (`folded`).
"""

from typing import TYPE_CHECKING

from lem.model.owner import held, pick, turns
from lem.model.owner.looks import Row
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.model.owner.looks import Look
    from lem.records.base import Moment
    from lem.records.questions import Question


def card_rows(look: Look) -> tuple[Row, ...]:
    """Each open card of the task's live session, oldest first, with the line of
    what waits for its answer and the line of the owner's rule of a pick by time; a card that
    asks his yes to the criteria gives no row while the criteria's row shows (`folded`)."""
    slug = look.record.task.slug
    hidden = folded(look)
    return tuple(
        Row(
            kind="card",
            key=card_key(slug, one),
            task=slug,
            since=one.asked,
            card=one.id,
            prompt=one.question,
            meanwhile=one.meanwhile,
            takes=pick.line(look.pick, look.record, one),
        )
        for one in waiting_cards(look)
        if card_key(slug, one) not in hidden
    )


def card_key(slug: str, card: Question) -> str:
    """The key of a card's row."""
    return f"card:{slug}:{card.id}"


def waiting_cards(look: Look) -> tuple[Question, ...]:
    """The cards of the task's live session that wait for the owner's answer."""
    task, session = look.record.task, look.session
    if session is None or not session.live:
        return ()
    return tuple(
        one
        for one in task.questions
        if one.topic == "card" and one.answer is None and one.id in session.cards
    )


def folded(look: Look) -> frozenset[str]:
    """The keys of the open cards that ask the owner's yes to the criteria while the
    criteria's row shows: each card asked since that question began. The shape asks that yes
    on one page and opens no other in that time (`stages/interview.md`, step 6), so the one
    question has one row; while the session works, the criteria's row goes and the card's
    row shows."""
    since = criteria_since(look)
    if since is None:
        return frozenset()
    slug = look.record.task.slug
    return frozenset(
        card_key(slug, one) for one in waiting_cards(look) if one.asked >= since
    )


def criteria_since(look: Look) -> Moment | None:
    """When the owner's question of the criteria began, while its row shows: the hold's
    moment, or the end of the interview's questions when that came later; else None."""
    shown = held.hold_rows(look)
    if not shown or shown[0].kind != "criteria":
        return None
    task = look.record.task
    hold = task.hold
    if not isinstance(hold, OwnerHold):
        return None
    ended = turns.asked(task)
    return hold.since if ended is None else max(hold.since, ended)
