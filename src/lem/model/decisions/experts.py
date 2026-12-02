"""A decision of the experts, the last level of the ladder (`stages/ladder.md`, level 4): its
answers come from the experts' record, each with the model family of its seat, never from the
lead's words; experts of two model families or more, each for the option taken, settle it and
keep the pull request green. One family alone (one expert, two seats of one agent), answers that
split, or a decision of the release before with no answers on record leave it the owner's.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.decisions.ladder import CODE
from lem.model.decisions.words import spaced

if TYPE_CHECKING:
    from lem.records.decisions import Answered, Level, Taken

LEVEL: Level = "experts"
# The fewest model families whose experts, each for the option taken, settle a decision.
FAMILIES = 2


def settled(decision: Taken) -> bool:
    """Whether experts of two model families or more on record each took the option the
    decision took."""
    families = {answer.family for answer in decision.answered}
    held = all(answer.pick == decision.chose for answer in decision.answered)
    return decision.by == LEVEL and len(families) >= FAMILIES and held


def one_family(decision: Taken) -> bool:
    """Whether the experts took a decision that no two model families settled."""
    return decision.by == LEVEL and not settled(decision)


def refused(by: Level, answered: tuple[Answered, ...], chose: str) -> Refusal | None:
    """The experts' answers go with `--by experts`, and when every one of them picked one
    option, `--chose` is that option word for word."""
    if not answered:
        return None
    if by != LEVEL:
        return Refusal(
            CODE,
            "--experts is the record of the experts' answers",
            "it goes with --by experts",
        )
    picks = {answer.pick for answer in answered}
    taken = spaced(chose)
    if len(picks) != 1 or None in picks or picks == {taken}:
        return None
    return Refusal(
        CODE,
        f"every expert picked {picks.pop()!r}, and --chose says {taken!r}",
        "--chose takes the experts' option word for word, as the brief gave it",
    )
