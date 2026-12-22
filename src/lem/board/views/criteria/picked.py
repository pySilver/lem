"""Which experts picked the option a decision of the experts took, in the words of its row
(`says.how_who`) and the marks of its options (`story.option_of`): by the answers on record
(`model/decisions/answered.py`, as the pull request counts them), else, for a decision of the
release before with none on record, by the experts it names."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.views.criteria.terms import EXPERTS
from lem.model.asks.number_words import word_of
from lem.model.decisions import answered

if TYPE_CHECKING:
    from lem.records.decisions import Taken

# Each of the experts who answered, by their count: both for two, else the count in words.
EACH = MappingProxyType({2: "both"})
EACH_OF = "all {0}"


def said(taken: Taken) -> str:
    """The words after who took it: that each expert who answered picked it, and how many of
    those named gave no answer; none for one expert alone, whom who took it names already, or
    when the record gives no count."""
    count = answered.settled(taken)
    if count is None:
        return ""
    silent = len(taken.advisers) - count
    if silent > 0:
        others = "other" if silent == 1 else f"other {word_of(silent)}"
        who = f"the {answered.of(count)} that answered"
        return f", as {who} picked it (the {others} gave no answer)"
    if count == 1:
        return ""
    return f", as {EACH.get(count, EACH_OF.format(word_of(count)))} picked it"


def names(taken: Taken) -> tuple[str, ...]:
    """Each expert named, when the answers on record are as many, each for the option taken,
    or none are on record; none else, since the record does not say who answered."""
    advisers = taken.advisers or tuple(EXPERTS)
    count = answered.count(taken)
    held = all(answer.pick == taken.chose for answer in taken.answered)
    if count is not None and (count != len(advisers) or not held):
        return ()
    return tuple(EXPERTS.get(key, key) for key in advisers)
