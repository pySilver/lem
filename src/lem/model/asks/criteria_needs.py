"""The cards the criteria's ask needs (criteria 2 and 3 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, and its plan talk, question 5).

While the newest read of this text flagged a criterion or the families split
(`criteria_above.doubted`), the ask needs the session's card for each criterion the read names by
its number (`flagged_on`, `split_on`); a read of the release before, with no numbers, needs as
many criterion cards as it flagged, and one that only split needs none (the plan's decision 23).
The code check's line and its obstacle cards are `verdict_needs.py`'s: while the grilling read
this text, a card for each obstacle that the line names as stopping a criterion, matched by its
place and that criterion (`docs/plans/2026-12-09-lem-proposes-the-split.md`, criterion 9). A
missing card refuses the ask before anything is written.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.asks import verdict_needs
from lem.model.asks.criteria_above import doubted
from lem.model.asks.criteria_cards import CODE
from lem.model.asks.read_words import numbers_of

if TYPE_CHECKING:
    from lem.model.asks.code_grilled import Grilled
    from lem.model.asks.criteria_cards import Cards
    from lem.records.task import Task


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


def refused(task: Task, cards: Cards | None, grilled: Grilled) -> Refusal | None:
    """Why the criteria's ask of `task` may not go with the cards `cards`: a doubted criterion
    with no card, or the code check's line and its obstacle cards against the grilling
    `grilled`; or None."""
    refusal = criteria_refused(task, cards)
    if refusal is not None:
        return refusal
    return verdict_needs.refused(task.slug, cards, grilled)
