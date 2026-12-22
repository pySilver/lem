"""How many experts settled a decision of theirs, by the answers on record, so that a seat that
gave no answer is not counted: the one count of each line that a person reads, on the board, in
the pull request, at the review's stop and in the squash commit. The words that enter the digest
of the owner's approval of a merge do not read it (`model/landing/green_words.taken_by`)."""

from typing import TYPE_CHECKING

from lem.model.asks.number_words import word_of
from lem.model.decisions.experts import LEVEL

if TYPE_CHECKING:
    from lem.records.decisions import Taken


def count(decision: Taken) -> int | None:
    """The experts' answers on record; None for a decision of another level, or for one with
    no answers on record (of the release before), whose experts only `advisers` names."""
    if decision.by != LEVEL or not decision.answered:
        return None
    return len(decision.answered)


def settled(decision: Taken) -> int | None:
    """How many experts settled a decision of theirs: the answers on record, else the experts
    it names; None with neither on record, and for a decision of another level."""
    if decision.by != LEVEL:
        return None
    return count(decision) or len(decision.advisers) or None


def named(decision: Taken, noun: str = "expert") -> str:
    """The experts who settled a decision of theirs, each a `noun`: "one expert", "two
    experts", and "the experts" when the record gives no count."""
    found = settled(decision)
    if found is None:
        return f"the {noun}s"
    return of(found, noun)


def of(found: int, noun: str = "expert") -> str:
    """A count of experts in words: "one expert", "two experts"."""
    said = f"{word_of(found)} {noun}"
    return said if found == 1 else f"{said}s"
