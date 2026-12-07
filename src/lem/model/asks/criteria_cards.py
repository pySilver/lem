"""The session's cards of the criteria page, the file of `lem ask put SLUG --criteria --cards FILE`
(criteria 2, 3, 4 and 6 of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`).

Each card is a `### ` section: `### Criterion N: DOUBT` for a criterion the personas flagged or
the families answered differently, `### Obstacle K: PLACE` for an obstacle the grilling found, K
numbering the obstacles of the page from 1, so that each option has its own code on the page
(`3b`, `O1b`). A card holds the case, the doubt or why the obstacle can stop the work, two
options with what each costs, the line of how to take one, and the session's own view on a
`Lem's read:` line. The file's other text, before its first card, is the session's too, such as
the grilling's line `said` when no agent started. Lem puts the cards after the criteria and its
own line under each: Lem acts on its read only on the owner's answer, and Yes keeps the criteria
as they are. So no card carries a recommended option, and "go alone" and "busy" take no pick
from it.

`cards_checked.py` checks the cards' form and counts what the owner reads of them.
"""

import re
from typing import Literal

from lem.kernel.errors import Refusal
from lem.model.criteria import fences
from lem.model.criteria.layout import code_of
from lem.records.base import Frozen

HEADING = re.compile(
    r"^###\s+(?P<kind>Criterion|Obstacle)\s+(?P<number>\d+):\s*(?P<title>\S.*)$"
)
CARD_START = re.compile(r"^###\s")
CODE = "criteria-cards"
# Lem's heading over the cards, so that they stand apart from the criteria's last part.
HEADED = "## The flags and obstacles"
LEMS = "*Lem acts on Lem's read only on the owner's answer. Yes keeps the criteria as they are.*"
FORM = (
    "write each card as a ### Criterion N: DOUBT or ### Obstacle K: PLACE section with a "
    "Lem's read: line, then run lem ask put SLUG --criteria --cards FILE again"
)

type Kind = Literal["criterion", "obstacle"]


class Card(Frozen, frozen=True, kw_only=True):
    """One card: its kind, its number (the criterion's, or the obstacle's on the page), its
    title after the colon (the doubt, or the place), and its whole text, heading too."""

    kind: Kind
    number: int
    title: str
    text: str

    def named(self) -> str:
        """How a refusal names the card: "the card of criterion 3"."""
        return f"the card of {self.kind} {self.number}"


class Cards(Frozen, frozen=True, kw_only=True):
    """The cards file: the session's other text before the first card, and the cards."""

    other: str = ""
    cards: tuple[Card, ...] = ()

    def numbers(self, kind: Kind) -> tuple[int, ...]:
        """The numbers of the cards of `kind`, in their order."""
        return tuple(card.number for card in self.cards if card.kind == kind)


def heads_of(rows: list[str]) -> list[int]:
    """The index of each `### ` line outside a code block."""
    code = code_of(fences.fences(rows))
    return [
        index
        for index, row in enumerate(rows)
        if index not in code and CARD_START.match(row)
    ]


def spans_of(rows: list[str]) -> list[tuple[int, int]]:
    """The first line of each card and the line after its last; none in a file with no card
    heading, whose text is all the session's other text."""
    heads = heads_of(rows)
    if not heads:
        return []
    stops = [*heads[1:], len(rows)]
    return list(zip(heads, stops, strict=True))


def card_of(rows: list[str], start: int, stop: int, path: str) -> Card:
    """The card whose heading is line `start`, up to line `stop`; a heading of another form is
    refused."""
    heading = rows[start].strip()
    found = HEADING.match(heading)
    if found is None:
        raise Refusal(CODE, f"{path}: {heading!r} is no card heading", FORM)
    kind: Kind = "criterion" if found["kind"] == "Criterion" else "obstacle"
    text = "\n".join(rows[start:stop])
    return Card(
        kind=kind,
        number=int(found["number"]),
        title=found["title"].strip(),
        text=text.strip("\n"),
    )


def cards_of(text: str, path: str) -> Cards:
    """The cards of the file `path`, whose text is `text`, read; a heading of a card of
    another form is refused."""
    rows = text.split("\n")
    spans = spans_of(rows)
    cards = tuple(card_of(rows, *span, path) for span in spans)
    first = spans[0][0] if spans else len(rows)
    other = "\n".join(rows[:first])
    return Cards(other=other.strip("\n"), cards=cards)


def shown(cards: Cards) -> str | None:
    """The cards as the page shows them: under Lem's heading, the other text, then each card
    with Lem's line under it; None with neither."""
    parts = [cards.other] if cards.other.strip() else []
    parts.extend(f"{card.text}\n\n{LEMS}" for card in cards.cards)
    if not parts:
        return None
    return "\n\n".join((HEADED, *parts))
