"""A card of a task's session in the owner's Inbox: the page's own question as one question of
the Inbox (his pick there is `card_answers.py`'s).

A card that asks one thing, with options or in words, goes as one question with the page's
words; one with several questions, or with values to tune, goes as a note that sends him to the
task's session at the Mac.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

import msgspec

from lem.app.asking import saved
from lem.kernel.errors import Fault

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.app.asking.shape import Card, Option
    from lem.app.sessions.here import Here

TEXT = "text"
# The modes one question of the Inbox can carry, with the fence of each.
FENCES = MappingProxyType(
    {"single": "question", "multi": "question-multi", TEXT: "question-text"}
)
# The note of a card the Inbox cannot ask as one question: several questions, values to set, or
# a page whose card.json does not read.
SESSION = (
    "The Inbox cannot ask this card as one question: answer it in the task's session at the "
    "Mac."
)


def attached(called: Here, facts: tuple[RowFacts, ...]) -> tuple[RowFacts, ...]:
    """Each card row with the card its session saved, when it reads."""
    return tuple(with_card(called, found) for found in facts)


def with_card(called: Here, found: RowFacts) -> RowFacts:
    """The row with its card, or as it is."""
    row = found.row
    if row.kind != "card" or row.card is None:
        return found
    try:
        card = saved.metadata(called.folder(row.task), page_of(row.card))
    except Fault:
        return found
    return msgspec.structs.replace(found, card=card)


def page_of(key: str) -> str:
    """The page id at the end of a card's question id or its row's key."""
    return key.rpartition(":")[2]


def askable(card: Card | None) -> bool:
    """Whether the card is one question the Inbox can ask."""
    if card is None or len(card.prompts) != 1:
        return False
    return card.prompts[0].mode in FENCES


def question(card: Card) -> str:
    """The card's one question as a question block of the Inbox, in the page's words."""
    prompt = card.prompts[0]
    parts = [prompt.prompt]
    if prompt.context:
        parts.append(prompt.context)
    if prompt.mode != TEXT:
        parts.append("\n".join(choice(option) for option in prompt.options))
    recommended = " and ".join(one.label for one in prompt.options if one.recommended)
    if recommended and prompt.mode != TEXT:
        parts.append(f"Recommended: {recommended}")
    body = "\n\n".join(parts)
    fence = FENCES[prompt.mode]
    return f":::{fence}\n{body}\n:::"


def choice(option: Option) -> str:
    """One choice, with the option's gray line."""
    if option.subtitle:
        return f"- [ ] {option.label} — {option.subtitle}"
    return f"- [ ] {option.label}"
