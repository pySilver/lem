"""The decisions of the build in the pull request's text (`main:land.breaker_lines`,
`decided`, `after`): each stop of the circuit breaker with its cause and how it ended, and each
decision of the record with who took it and why, each one line that the folds of the text place
(`pr_folds.py`)."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing import pr_votes
from lem.model.decisions import answered, experts
from lem.model.landing import forge_reason, same_answer
from lem.model.landing.green_words import TAKEN_BY, counted_by
from lem.model.owner import picked
from lem.records.decisions import Breaker, Taken

if TYPE_CHECKING:
    from lem.records.task import Task

BREAKER_SAYS = MappingProxyType(
    {
        "irreversible": "the next step could not be reversed by a later no",
        "criteria": "no option of the ladder kept the approved criteria",
    }
)
STAMP = "%Y-%m-%d %H:%M UTC"


def helped(task: Task, breaker: Breaker) -> str:
    """How a stop of the breaker ended: the owner's help, or that it waits for him."""
    helps = (
        found.id
        for found in task.decisions
        if isinstance(found, Taken) and found.breaker == breaker.id
    )
    number = next(helps, None)
    if number is None:
        return "it waits for the owner"
    return f"the owner helped, decision {number}"


def breaker_line(task: Task, breaker: Breaker) -> str:
    """One stop of the build at the breaker: when, what, why, and how it ended."""
    cause = BREAKER_SAYS[breaker.cause]
    if breaker.irreversible:
        cause = f"{cause} ({breaker.irreversible})"
    stamp = breaker.at.strftime(STAMP)
    said = f"Why it stopped: {cause}; {helped(task, breaker)}."
    return (
        f"- the build stopped at breaker {breaker.id}, {stamp}: {breaker.what}. {said}"
    )


def who(decision: Taken) -> str:
    """Count the experts who answered, since the seats available at the log can differ.
    Two answers or more are counted after these words (`pr_votes.said`). An older decision
    without answers counts the experts it names (`green_words.counted_by`)."""
    count = answered.count(decision)
    if count is None:
        return counted_by(decision)
    return "one expert" if count == 1 else TAKEN_BY[decision.by]


def after(decision: Taken, one_lab: experts.OneLab, shown: str | None = None) -> str:
    """What follows the option a decision took: by whom, why (`forge_reason.of`), each level's
    word, and his word for a decision in his name, as `shown` gives it (the short line of its
    proof by default, `same_answer.proofs` in a list); for a pick by time, how long its card
    waited and its event's document. His `words` stay in the record. `one_lab`: `branch.one_lab`."""
    line = f", by {who(decision)}"
    if decision.unsettled:
        line = ", the lead's pick, which no level of the ladder settled"
    if decision.by == "owner" and decision.breaker is not None:
        line = f"{line}, his help on breaker {decision.breaker}"
    elif decision.waited is not None:
        waited = picked.minutes(decision.waited)
        line = (
            f"{line}, the recommended option of a card that waited {waited} with no answer "
            f"of the owner; its event is {picked.document(decision)}, below"
        )
    why = forge_reason.of(decision)
    line = f"{line}{pr_votes.said(decision, one_lab)}. {why}"
    if decision.proof is not None:
        line = line.rstrip()
        if not line.endswith((".", "!", "?")):
            line = f"{line}."
    levels = "; ".join(map(": ".join, decision.levels))
    if levels:
        line = f"{line} Each level: {levels}."
    return line + same_answer.labeled(decision, shown)


def line_of(decision: Taken, one_lab: experts.OneLab, shown: str | None = None) -> str:
    """One decision's line: what it decided, the option it took, and what follows it, with
    `shown` for its proof (`after`)."""
    return f'- {decision.what}: "{decision.chose}"{after(decision, one_lab, shown)}'


def lines_of(decisions: tuple[Taken, ...], one_lab: experts.OneLab) -> tuple[str, ...]:
    """The line of each decision of one list, in its order, each answer of the owner's whole
    once (`same_answer.proofs`)."""
    shown = same_answer.proofs(decisions)
    return tuple(
        line_of(found, one_lab, proof)
        for found, proof in zip(decisions, shown, strict=True)
    )


def taken_for(task: Task) -> tuple[Taken, ...]:
    """Each decision of the record that the owner did not take, in the order of the record: the
    ones the pull request lists as decided without a person (`pr_folds.without`)."""
    return tuple(
        found
        for found in task.decisions
        if isinstance(found, Taken) and found.by != "owner"
    )


def taken_lines(task: Task, one_lab: experts.OneLab) -> tuple[str, ...]:
    """The line of each decision taken for the owner (`taken_for`), as the pull request writes
    it with `one_lab`, the `branch.one_lab` of the proposal."""
    return lines_of(taken_for(task), one_lab)
