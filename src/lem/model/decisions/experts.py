"""A decision of the experts, the last level of the ladder (`stages/ladder.md`, level 4): its
question, its options and its answers come from the experts' record of the question, in the
task's own folder, never from the lead's words; each answer has the model family of the agent
the harness started for it. Experts of two model families or more, each for the option taken,
settle it and keep the pull request green. One family alone (one expert, two seats of one
agent), an answer whose agent nobody named or was not its seat's (a seat another agent took),
or a decision of the release before with no answers on record leave it the owner's.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.decisions.ladder import CODE
from lem.records.base import Frozen
from lem.records.decisions import Answered, Taken

if TYPE_CHECKING:
    from lem.records.decisions import Decision, Level

LEVEL: Level = "experts"
# The fewest model families whose experts, each for the option taken, settle a decision.
FAMILIES = 2
# The family of an answer whose agent the record cannot tell: never a second family.
UNKNOWN = "unknown"


class Briefed(Frozen, frozen=True, kw_only=True):
    """A question of a task to the experts, as their record holds it: the question, its
    options, each answer with its family, and the question's folder, which feeds one decision
    of the task and no second."""

    question: str
    options: tuple[str, ...]
    answered: tuple[Answered, ...]
    folder: str | None = None


def family(seat: str, agent: str | None) -> str:
    """The family of an answer: its seat's agent when the harness named that agent as the one
    it started, else unknown."""
    return seat if agent == seat else UNKNOWN


def settled(decision: Taken) -> bool:
    """Whether experts of two model families or more on record each took the option the
    decision took."""
    families = {answer.family for answer in decision.answered} - {UNKNOWN}
    held = all(answer.pick == decision.chose for answer in decision.answered)
    return decision.by == LEVEL and len(families) >= FAMILIES and held


def one_family(decision: Taken) -> bool:
    """Whether the experts took a decision that no two model families settled."""
    return decision.by == LEVEL and not settled(decision)


def taken_from(briefed: Briefed, what: str | None, options: tuple[str, ...]) -> Briefed:
    """The decision's question and options, from the experts' record; what the lead typed
    must be those, or it is refused."""
    if what is not None and what != briefed.question:
        raise Refusal(
            CODE,
            f"--what {what!r} is not the experts' question {briefed.question!r}",
            "leave --what out with --experts: the decision takes it from their record",
        )
    if options and options != briefed.options:
        raise Refusal(
            CODE,
            "--option is not the experts' options word for word",
            "leave --option out with --experts: the decision takes them from their record",
        )
    return briefed


def refused(by: Level, answered: tuple[Answered, ...], chose: str) -> Refusal | None:
    """The experts' answers go with `--by experts`, and `--chose` is the one option every
    answer picked, word for word."""
    if not answered:
        return None
    if by != LEVEL:
        return Refusal(
            CODE,
            "--experts is the record of the experts' answers",
            "it goes with --by experts",
        )
    picks = {answer.pick for answer in answered}
    if picks == {chose}:
        return None
    listed = ", ".join(
        sorted(repr(pick) if pick else "no option fit" for pick in picks)
    )
    return Refusal(
        CODE,
        f"the experts picked {listed}, and --chose says {chose!r}",
        "--chose takes the one option every expert picked, exactly as the brief gave it; experts "
        "that split "
        "settle nothing, and the lead's pick stands: --by lead --unsettled, with no --experts",
    )


def unused(decisions: tuple[Decision, ...], folder: str | None) -> None:
    """Refuse the experts' question `folder` when a decision of the task took it already: one
    brief, one decision."""
    if folder is None:
        return
    taken = [
        one.id for one in decisions if isinstance(one, Taken) and one.brief == folder
    ]
    if not taken:
        return
    raise Refusal(
        CODE,
        f"the experts' question {folder} fed decision {taken[0]} of this task already",
        "one brief settles one decision: ask the experts again with a brief of its own, lem "
        "experts brief --task SLUG ...",
    )
