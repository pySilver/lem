"""A decision of the experts, the last level of the ladder (`stages/ladder.md`, level 4): its
question, its options and its answers come from the experts' record of the question, in the
task's own folder, never from the lead's words; each answer has the model family of the agent
the harness started for it. Experts of two model families or more, each for the option taken,
settle it and keep the pull request green. Where `branch.one_lab` says `agent`, Lem's default,
one answer or more of a known family settle it too: the agent that built the change is the
first pair of eyes, and one expert, also of its lab, is the second. Where it says `owner`, only
two families do. An answer whose agent nobody named or was not its seat's (a seat another agent
took) never counts, so answers of unknown family alone, or a decision of the release before with
no answers on record, leave it the owner's with either value.
"""

from typing import TYPE_CHECKING, Literal

from lem.kernel.errors import Refusal
from lem.model.decisions.ladder import CODE
from lem.records.base import Frozen
from lem.records.decisions import Answered, Taken

if TYPE_CHECKING:
    from lem.records.decisions import Decision, Level

type OneLab = Literal["agent", "owner"]

LEVEL: Level = "experts"
# The fewest model families whose experts, each for the option taken, settle a decision.
FAMILIES = 2
# The family of an answer whose agent the record cannot tell: never a second family.
UNKNOWN = "unknown"
# The lead's own pick when no expert settles the question: the log then needs the question and
# the options in words, since no experts' record gives them.
UNSETTLED = (
    "the lead's pick stands: --by lead --unsettled, with the brief's question as --what, an "
    "--option for each of its options and no --experts"
)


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


def settled(decision: Taken, one_lab: OneLab) -> bool:
    """Whether the experts' answers on record each took the option the decision took, of two
    model families or more, or, where `one_lab` says `agent`, of one known family or more."""
    known = {answer.family for answer in decision.answered} - {UNKNOWN}
    held = all(answer.pick == decision.chose for answer in decision.answered)
    least = 1 if one_lab == "agent" else FAMILIES
    return decision.by == LEVEL and held and len(known) >= least


def by_one_lab(decision: Taken) -> bool:
    """Whether experts of one lab settled a decision that no two model families did."""
    return settled(decision, "agent") and not settled(decision, "owner")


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


def unanswered(brief: str | None) -> Refusal:
    """A decision `--by experts` with no expert's answer on record: with no brief, the fix
    names the question's folder; with one, how to save each answer, or the lead's pick."""
    if brief is None:
        return Refusal(
            CODE,
            "--by experts names no question of the experts, so no expert's answer backs it",
            "name the task's question with --experts FOLDER, the folder lem experts brief "
            "--task SLUG made, and leave out --what and --option: the decision takes them "
            "from the experts' record",
        )
    return Refusal(
        CODE,
        f"the experts' question {brief} holds no expert's answer yet",
        f"save each expert's answer with lem experts record --folder {brief} --expert NAME "
        f"--agent AGENT --task SLUG; when no expert answers, {UNSETTLED}",
    )


def refused(
    by: Level, answered: tuple[Answered, ...], chose: str, brief: str | None
) -> Refusal | None:
    """A decision `--by experts` carries an expert's answer from the record of `brief`; the
    answers go with `--by experts`, and `--chose` is the one option every answer picked."""
    if by == LEVEL and not answered:
        return unanswered(brief)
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
        f"that split settle nothing, and {UNSETTLED}",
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
