"""A card on the Inbox's Board, through `plannotator card create|move|say|list ... --json`: the
card Lem makes for a task, and what each command prints (`{"card": ...}`, and for `list`
`{"cards": [...], "total": n}`; Plannotator's `apps/hook/server/card-command.ts`). The Board
works only while the owner has it on; off, a command is refused with `board_off`."""

from typing import Literal

from lem.records.base import Frozen

# The Board's columns (`plannotator card --help`, 0.29.17).
type Column = Literal["backlog", "todo", "in_progress", "in_review", "done", "dropped"]


class Card(Frozen, frozen=True, kw_only=True):
    """A card: its id, its title, and the column it stands in."""

    id: str
    title: str
    column: str


class NewCard(Frozen, frozen=True, kw_only=True):
    """A card for a task: its title, its column, its first line, the thread it links, and the
    key that makes a second create of it change nothing."""

    title: str
    column: Column = "todo"
    say: str | None = None
    thread_id: str | None = None
    key: str | None = None


class CardReceipt(Frozen, frozen=True, kw_only=True):
    """What `create`, `move` and `say` print: the card as it is now."""

    card: Card


class CardList(Frozen, frozen=True, kw_only=True):
    """What `list` prints: the cards, and how many there are."""

    cards: tuple[Card, ...]
    total: int
