"""A card of a task's session in the owner's Inbox: the page's own question as one question of
the Inbox, sent as the task's session like every other question.

A card that asks one thing, with options or in words, goes as one question with the page's
words, when its words keep the block one question; one with several questions, with values to
tune, or with words that would end the block or add a line of its own, goes as a note that
sends him to the task's session at the Mac. A card past the owner's yes goes as the text that
Lem builds from the parts of its picture (`picture.py`), and none of its page's free words. His
reply comes into that session, which reads it and ends the card
(`harness/claude-code/ask-owner.md`): no code matches his words to an option.
"""

import re
from types import MappingProxyType
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import card_lines, picture
from lem.app.asking import saved
from lem.kernel.errors import Fault

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.app.asking.shape import Card, Prompt
    from lem.app.sessions.here import Here

TEXT = "text"
# The words that open a line of the block's own (`plannotator inbox --help`, "Only in the Inbox",
# "Decision lines and picture choices", "Before and after", "Trade-offs and prototypes", read
# 2026-12-01).
KEYWORDS = (
    "recommended",
    "stopped",
    "holds up",
    "replaces",
    "stakes",
    "shows",
    "why",
    "reversible",
    "where",
    "before",
    "after",
    "source",
    "pros",
    "cons",
    "prototype",
    "run",
    "watching",
)
# A line the Inbox reads as a part of the block, not as the page's words: its end, a choice, or
# one of its own lines (`plannotator inbox --help`, "Asking the reviewer questions", read
# 2026-12-01).
OWN_WORDS = "|".join(KEYWORDS)
OWN_LINE = re.compile(rf"^\s*(:::|[-*+] \[[ xX]\]|({OWN_WORDS}):)", re.IGNORECASE)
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
    """Whether the card is one question the Inbox can ask, in words that keep it one."""
    if card is None or len(card.prompts) != 1:
        return False
    prompt = card.prompts[0]
    return prompt.mode in FENCES and sayable(prompt)


def sayable(prompt: Prompt) -> bool:
    """Whether the card's words keep the block one question: a card past the owner's yes by
    the parts of its picture (`picture.py`); any other by its page's words, a prompt of one
    line, no line of the context the Inbox reads as its own, and each option's label and gray
    line on one line, the label not empty."""
    if prompt.agreed:
        return picture.sayable(prompt)
    lines = (prompt.context or "").splitlines()
    if "\n" in prompt.prompt or any(
        OWN_LINE.match(line) for line in (prompt.prompt, *lines)
    ):
        return False
    words = [option.label + (option.subtitle or "") for option in prompt.options]
    empty = any(not option.label.strip() for option in prompt.options)
    return not empty and not any("\n" in one for one in words)


def question(card: Card, meanwhile: str | None = None) -> str:
    """The card's one question in the Inbox: a card past the owner's yes from the parts of its
    picture, with the line of what waits that its task's record keeps (`picture.py`); any
    other as a question block in its page's words."""
    prompt = card.prompts[0]
    if prompt.agreed:
        return picture.question(prompt, meanwhile)
    parts = [prompt.prompt]
    if prompt.context:
        parts.append(prompt.context)
    if prompt.mode != TEXT:
        parts.append(card_lines.choices(prompt.options))
    marked = card_lines.recommended(prompt)
    if marked is not None:
        parts.append(f"Recommended: {marked.label}")
    body = "\n\n".join(parts)
    fence = FENCES[prompt.mode]
    return f":::{fence}\n{body}\n:::"
