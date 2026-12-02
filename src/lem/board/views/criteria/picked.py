"""Which experts picked the option a decision of the experts took, in the words of its row
(`says.how_who`) and the marks of its options (`story.option_of`): by the answers on record
(`model/decisions/answered.py`, as the pull request counts them), else, for a decision of the
release before with none on record, by the experts it names."""

from typing import TYPE_CHECKING

from lem.board.views.criteria.terms import EXPERTS
from lem.model.decisions import answered

if TYPE_CHECKING:
    from lem.records.decisions import Taken


def said(taken: Taken) -> str:
    """The words after who took it: both, the one expert, or the one that answered of two."""
    named = len(taken.advisers or EXPERTS)
    count = answered.count(taken) or named
    if count < named:
        return (
            ", as the one expert that answered picked it; the other gave no answer on "
            "record"
        )
    return ", as the one expert picked it" if count == 1 else ", as both picked it"


def names(taken: Taken) -> tuple[str, ...]:
    """Each expert named, when the answers on record are as many, each for the option taken,
    or none are on record; none else, since the record does not say who answered."""
    advisers = taken.advisers or tuple(EXPERTS)
    count = answered.count(taken)
    held = all(answer.pick == taken.chose for answer in taken.answered)
    if count is not None and (count != len(advisers) or not held):
        return ()
    return tuple(EXPERTS.get(key, key) for key in advisers)
