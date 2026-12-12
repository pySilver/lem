"""The checks of the session's cards (`criteria_cards.py`; criteria 2, 3 and 6 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): each card has a `Lem's read:`
line, the obstacle cards are numbered 1, 2, 3 in order, each titled `PLACE stops criterion N`, the
code check's line has its form (`code_check.py`), and Lem counts what the owner reads
(`words_read.counted`): a card over `CARD` words, or the other text over `CARDS_OTHER`, is
refused with its count. A closed fold of a card counts nothing, and a fold left open in a card or
in the other text is refused (`words_read.balanced`): Lem places each card apart, with its own
line under it.
"""

import re

from lem.kernel.errors import Refusal
from lem.model.asks import code_check, words_read
from lem.model.asks.criteria_cards import CODE, FORM, Cards, cards_of

READ = re.compile(r"^[*_]*Lem['’]s read:", re.IGNORECASE)
WORDS = "ask-words"
SHORTER = (
    "cut that text, or move its detail into a closed fold (<details> with no open), then run "
    "lem ask put SLUG --criteria --cards FILE again"
)


def over(path: str, what: str, count: int, limit: int) -> Refusal | None:
    """The refusal of the text `what` of the file `path` at `count` words over `limit`, or
    None when it is within it."""
    if count <= limit:
        return None
    return Refusal(WORDS, f"{path}: {what} has {count} words, {limit} at most", SHORTER)


def counted_fault(cards: Cards, path: str) -> Refusal | None:
    """The first text of `cards` over its limit, named with its count, or None; refused for a
    text with a fold left open."""
    for card in cards.cards:
        words_read.balanced(card.text, f"{path}: {card.named()}", WORDS)
        count = words_read.counted(card.text)
        refusal = over(path, card.named(), count, words_read.CARD)
        if refusal is not None:
            return refusal
    words_read.balanced(cards.other, f"{path}: the text outside the cards", WORDS)
    count = words_read.counted(cards.other)
    return over(path, "the text outside the cards", count, words_read.CARDS_OTHER)


def read_in(text: str) -> bool:
    """Whether `text` has a `Lem's read:` line."""
    lines = (line.strip() for line in text.split("\n"))
    return any(map(READ.match, lines))


def form_fault(cards: Cards, path: str) -> Refusal | None:
    """A card with no `Lem's read:` line, or obstacles not numbered 1, 2, 3 in order, or None."""
    for card in cards.cards:
        if not read_in(card.text):
            return Refusal(
                CODE, f"{path}: {card.named()} has no Lem's read: line", FORM
            )
    obstacles = cards.numbers("obstacle")
    if obstacles == tuple(range(1, len(obstacles) + 1)):
        return None
    listed = list(obstacles)
    said = f"{path}: the obstacle cards are numbered {listed}, not 1, 2, 3 in order"
    return Refusal(CODE, said, FORM)


def check_fault(cards: Cards, path: str) -> Refusal | None:
    """An obstacle card whose title names no place and criterion it stops, or a code check
    line of neither form; or None."""
    for card in cards.cards:
        if card.kind == "obstacle" and code_check.card_pair(card.title) is None:
            said = f"{path}: {card.named()} is titled {card.title!r}, not PLACE stops criterion N"
            return Refusal(CODE, said, code_check.FORM)
    if cards.verdict is None or code_check.verdict_of(cards.verdict) is not None:
        return None
    return Refusal(
        CODE,
        f"{path}: the line {cards.verdict!r} has no form of a Code check: line",
        code_check.FORM,
    )


def checked(text: str, path: str) -> Cards:
    """The cards of the file `path`, read and checked: their form, then their counts."""
    cards = cards_of(text, path)
    refusal = (
        form_fault(cards, path)
        or check_fault(cards, path)
        or counted_fault(cards, path)
    )
    if refusal is not None:
        raise refusal
    return cards
