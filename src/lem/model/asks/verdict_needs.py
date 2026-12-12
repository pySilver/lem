"""What the code check's line asks of the cards (criterion 9 of
`docs/plans/2026-12-09-lem-proposes-the-split.md`, and its ladder's decisions 21 and 25).

When no grilling read the text the page shows (`code_grilled.py`), Lem writes the line itself:
a line of the session's is refused, "Reachable as written" too, and so is an obstacle card,
which no line names. While the grilling read it, the ask needs the session's line; each pair it
names is a place of the grilling and a criterion that an obstacle there touches, and has its own
obstacle card, so two obstacles at one place that stop two criteria need two cards; an obstacle
card for a pair the line does not name is refused, and "Reachable as written" takes none. Each
refusal comes before anything is written.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.asks.code_check import FORM, card_pair, verdict_of
from lem.model.asks.criteria_cards import CODE

if TYPE_CHECKING:
    from lem.model.asks.code_check import Pair, Verdict
    from lem.model.asks.code_grilled import Grilled
    from lem.model.asks.criteria_cards import Card, Cards

LEAVE_OUT = (
    "leave the Code check: line and every obstacle card out of the cards file, since Lem "
    "writes the line itself, then run lem ask put {slug} --criteria --cards FILE again"
)


def form_of(slug: str) -> str:
    """The form of the line and its cards, as the fix of a refusal of the task `slug` names
    it."""
    return FORM.replace("SLUG", slug)


def obstacles_in(cards: Cards | None) -> tuple[Card, ...]:
    """The obstacle cards of `cards`, in their order."""
    found = cards.cards if cards else ()
    return tuple(card for card in found if card.kind == "obstacle")


def none_refused(slug: str, cards: Cards | None, why: str) -> Refusal | None:
    """A line or an obstacle card of the session's when no grilling read this text, for the
    reason `why`; or None."""
    said = cards.verdict if cards else None
    obstacles = obstacles_in(cards)
    if said is None and not obstacles:
        return None
    what = f"the line {said!r}" if said else obstacles[0].named()
    return Refusal(
        CODE,
        f"the code check read none of the criteria of {slug} ({why}), and the cards hold "
        f"{what}",
        LEAVE_OUT.format(slug=slug),
    )


def unread(slug: str, verdict: Verdict, grilled: Grilled) -> Refusal | None:
    """A pair of the line that no obstacle of the grilling touches, or None."""
    for pair in verdict.pairs:
        if not grilled.touches(pair):
            places = "; ".join(
                f"{found.place} (criterion {found.criterion})"
                for found in grilled.pairs
            )
            return Refusal(
                CODE,
                f"the Code check: line of {slug} names {pair.said()}, and no obstacle of the "
                f"grilling touches that criterion there (the grilling's: {places})",
                form_of(slug),
            )
    return None


def extra(slug: str, verdict: Verdict, cards: Cards | None) -> Refusal | None:
    """An obstacle card of a pair the line does not name, or of a pair a card before it
    took; or None."""
    seen: set[Pair | None] = set()
    for card in obstacles_in(cards):
        pair = card_pair(card.title)
        if pair not in verdict.pairs or pair in seen:
            return Refusal(
                CODE,
                f"{card.named()} of {slug} is for no obstacle of its own that the line "
                f"{verdict.line!r} names",
                form_of(slug),
            )
        seen.add(pair)
    return None


def carded(slug: str, verdict: Verdict, cards: Cards | None) -> Refusal | None:
    """A pair of the line with no obstacle card, or an obstacle card of a pair the line does
    not name; or None."""
    titled = {card_pair(card.title) for card in obstacles_in(cards)}
    for pair in verdict.pairs:
        if pair not in titled:
            return Refusal(
                CODE,
                f"the Code check: line of {slug} names {pair.said()}, and the cards have no "
                f"card for it: ### Obstacle K: {pair.said()}",
                form_of(slug),
            )
    return extra(slug, verdict, cards)


def refused(slug: str, cards: Cards | None, grilled: Grilled) -> Refusal | None:
    """Why the code check's line and the obstacle cards of `cards` may not go on the page of
    `slug`, whose grilling is `grilled`; or None."""
    if grilled.none is not None:
        return none_refused(slug, cards, grilled.none)
    said = cards.verdict if cards else None
    verdict = None if said is None else verdict_of(said)
    if verdict is None:
        return Refusal(
            CODE,
            f"the grilling read the criteria of {slug}, and the cards have no Code check: "
            "line of its form",
            form_of(slug),
        )
    return unread(slug, verdict, grilled) or carded(slug, verdict, cards)
