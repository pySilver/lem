"""The cards the criteria's ask needs (criteria 2 and 3 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, and its plan talk, question 5).

While the newest read of this text flagged a criterion or the families split
(`criteria_above.doubted`), the ask needs the session's card for each criterion the read names by
its number (`flagged_on`, `split_on`); a read of the release before, with no numbers, needs as
many criterion cards as it flagged, and one that only split needs none (the plan's decision 23).
While the grilling read this text, the ask needs a card for each obstacle it found, matched by
its place. A missing card refuses the ask before anything is written.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.asks.criteria_above import doubted
from lem.model.asks.criteria_cards import CODE
from lem.model.asks.read_words import numbers_of

if TYPE_CHECKING:
    from lem.model.asks.criteria_cards import Cards
    from lem.records.grilling import Grilling
    from lem.records.task import Task

# The places in the code of the obstacles of a grilling.
type Places = tuple[str, ...]
# A code mark of Markdown, which a card's title may put round a place.
MARK = "`"


def places_of(grilling: Grilling | None) -> Places:
    """The place of each obstacle the grilling found, once each, in its order."""
    if grilling is None:
        return ()
    places = (
        obstacle.place for grill in grilling.grills for obstacle in grill.obstacles
    )
    return tuple(dict.fromkeys(places))


def fix_of(slug: str, card: str) -> str:
    """The fix of a missing card: the card to write, and the command again."""
    return (
        f"write the card {card} into the cards file: the case, the doubt in one line, two "
        "options with what each costs, how to take one, and a Lem's read: line; then run "
        f"lem ask put {slug} --criteria --cards FILE"
    )


def criteria_refused(task: Task, cards: Cards | None) -> Refusal | None:
    """A criterion the newest read of this text doubts with no card, or None."""
    read = doubted(task)
    if read is None:
        return None
    have = set(cards.numbers("criterion")) if cards else set()
    named = sorted({*read.flagged_on, *read.split_on})
    missing = [number for number in named if number not in have]
    if missing:
        said = numbers_of(tuple(missing))
        return Refusal(
            CODE,
            f"the personas doubt {said} of {task.slug}, and the cards have no card for it",
            fix_of(task.slug, f"### Criterion {missing[0]}: DOUBT"),
        )
    if not named and len(have) < read.flagged:
        return Refusal(
            CODE,
            f"the personas flagged {read.flagged} criteria of {task.slug}, and the cards "
            f"have {len(have)} criterion cards",
            fix_of(task.slug, "### Criterion N: DOUBT for each flagged criterion"),
        )
    return None


def named_in(place: str, cards: Cards | None) -> bool:
    """Whether an obstacle card of `cards` names `place` in its title, code marks left out."""
    found = cards.cards if cards else ()
    obstacles = [card for card in found if card.kind == "obstacle"]
    titles = [card.title.replace(MARK, "") for card in obstacles]
    bare = place.replace(MARK, "").strip()
    return any(bare in title for title in titles)


def obstacles_refused(slug: str, cards: Cards | None, places: Places) -> Refusal | None:
    """An obstacle of `places` with no card whose place names it, or None."""
    missing = [place for place in places if not named_in(place, cards)]
    if not missing:
        return None
    place = missing[0]
    return Refusal(
        CODE,
        f"the code check found an obstacle of {slug} at {place}, and the cards have no card "
        "for it",
        fix_of(slug, f"### Obstacle K: {place}"),
    )


def refused(task: Task, cards: Cards | None, places: Places) -> Refusal | None:
    """Why the criteria's ask of `task` may not go with the cards `cards`: a doubted criterion
    or an obstacle of `places` with no card; or None."""
    refusal = criteria_refused(task, cards)
    if refusal is not None:
        return refusal
    return obstacles_refused(task.slug, cards, places)
