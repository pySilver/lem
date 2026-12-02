"""How many experts answered a decision of theirs, by the answers on record: the one count that
the pull request's row (`app/landing/pr_decisions.who`) and the board's words for the decision
(`board/views/criteria/picked.py`) both read, so that a seat that gave no answer counts in
neither."""

from typing import TYPE_CHECKING

from lem.model.decisions.experts import LEVEL

if TYPE_CHECKING:
    from lem.records.decisions import Taken


def count(decision: Taken) -> int | None:
    """The experts' answers on record; None for a decision of another level, or for one with
    no answers on record (of the release before), whose experts only `advisers` names."""
    if decision.by != LEVEL or not decision.answered:
        return None
    return len(decision.answered)
