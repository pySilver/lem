"""The step of a card of a task's session (`board_task.card_step` on `main`): the card's own page
in a frame of the board, to read, with where the owner answers it, the task's session at the Mac
or its thread in his Inbox, or the session alone when the Inbox holds the card as a note; a card
that no longer waits says what took effect."""

from typing import TYPE_CHECKING
from urllib.parse import quote

from lem.board.inputs.task.steps import Card
from lem.board.views.panel import confirm, inbox, ways
from lem.board.views.panel.asked import page_of
from lem.board.views.panel.common import stamp

if TYPE_CHECKING:
    from lem.board.inputs.task.steps import NotNow
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Row, Rows
    from lem.records.questions import Question

STEP = "card-step"
WHERE = (
    "Answer this card in the task’s session at the Mac, or in its thread in your Inbox."
)
# A card the Inbox holds as a note, not a question: several questions, or values to set.
NOTED = "Answer this card in the task’s session at the Mac: the Inbox has a note of it."
GONE = (
    "This card no longer waits for you: the session that put it up no longer runs, or it "
    "holds no such card."
)


def card(world: World, seen: Seen, rows: Rows, page: str) -> Card | NotNow:
    """The step of the card `page` of the task of `seen`, with its rows of what waits."""
    slug = seen.record.task.slug
    row = row_of(rows, page)
    if row is None:
        return ended(world, seen, page)
    return Card(
        label="A card of the task’s session",
        eyebrow="Card · the task’s session asks",
        frame=frame_of(world, slug, page),
        title=row.prompt or "The card of the task’s session",
        keep=f"card-{page}",
        where=NOTED if inbox.noted(world, slug, (row,)) else WHERE,
        inbox=ways.inbox_link(world, slug, (row,)),
        back=confirm.back(world, slug),
    )


def row_of(rows: Rows, page: str) -> Row | None:
    """The row of the open card `page`, or None."""
    cards = (one for one in rows if one.kind == "card")
    return next((one for one in cards if paged(one.card, page)), None)


def paged(card: str | None, page: str) -> bool:
    """Whether the card's question id names the page `page`."""
    return card is not None and card.startswith("card:") and page_of(card) == page


def frame_of(world: World, slug: str, page: str) -> str:
    """The card's own page, which the board serves in a frame."""
    parts = (world.viewer.base, "tasks", quote(slug, safe=""), "cards")
    named = quote(page, safe="")
    return "/".join((*parts, named, ""))


def ended(world: World, seen: Seen, page: str) -> NotNow:
    """A card that no longer waits: what took effect. It has no key, so every board shows this
    line in the card's place (`app.js`)."""
    slug = seen.record.task.slug
    asked = next(
        (one for one in seen.record.task.questions if paged(one.id, page)), None
    )
    if asked is None or asked.answer is None:
        return confirm.not_now(world, slug, GONE, card=STEP)
    said = f"{took(world, asked)}. This card no longer waits for you."
    return confirm.not_now(world, slug, said, card=STEP)


def took(world: World, asked: Question) -> str:
    """`B was taken in the session at 15:42`; an answer that Lem 0.4.6 took on the board says
    so, from the phone or the computer, and a pick by time says that Lem took it."""
    made = asked.answer
    if made is None:
        return "The card was closed"
    if made.decision is not None:
        return (
            f"Lem took the recommended option {made.label} at {stamp(world, made.at)}"
        )
    board = made.source == "board"
    where = "on the board" if board else "in the session"
    device = f", from the {made.device}" if board and made.device else ""
    at = stamp(world, made.at)
    return f"{made.label} was taken {where} at {at}{device}"
