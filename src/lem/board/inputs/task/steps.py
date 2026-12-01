"""The step of a card of the task's session, a page of the panel to read
(`/tasks/SLUG/card/PAGE`); and the step that says why there is nothing to read now."""

from lem.board.inputs.parts import Input, Link
from lem.board.inputs.text import Href, Inline, Plain


class NotNow(Input, frozen=True, kw_only=True):
    """A step with nothing to read now (`This card no longer waits for you`): its id, what it
    says and the way back."""

    id: Plain
    said: Inline
    back: Link


class Card(Input, frozen=True, kw_only=True):
    """A card of the task's session on the board, to read: its label and eyebrow, the card's
    page in its frame, its title, the id a refresh keeps it by, where the owner answers it, its
    thread in his Inbox once a message of it went there, and the way back."""

    label: Plain
    eyebrow: Plain
    frame: Href
    title: Plain
    keep: Plain
    where: Inline
    inbox: Link | None = None
    back: Link
