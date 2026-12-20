"""The first settings of the interview, as the owner saw them on his Inbox question.

Lem offers one change per setting. The other label of each pair is the proposed choice.
A pick changes that setting even beside Keep. The proof quotes a label he actually picked.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.decisions import marks
from lem.model.owner.sentences import folded
from lem.records.decisions import Taken

if TYPE_CHECKING:
    from lem.records.asks import Question
    from lem.records.task import Task

LABELS = MappingProxyType(
    {
        marks.CAREFUL: ("careful", "not careful"),
        "the stop after the plan": ("stop after the plan", "build"),
        "brainstorm first, or the interview": ("brainstorm first", "interview"),
    }
)
ALL = "keep all three"
BOTH = "keep both"


def identity(choice: Taken) -> tuple[str, str, str] | None:
    """One setting from one reply. A breaker has its own proof and effect."""
    proof = choice.proof
    if choice.by != "owner" or choice.breaker is not None:
        return None
    if proof is None or proof.source != "reply" or not proof.reply:
        return None
    what = folded(choice.what)
    if what not in LABELS:
        return None
    return proof.thread or "", proof.reply, what


def previous(task: Task, choice: Taken) -> Taken | None:
    """A restart can log a setting twice. Only the same choice from the same
    reply is a retry. The other settings on the reply have decisions of their own."""
    key = identity(choice)
    if key is None:
        return None
    for one in task.decisions:
        if not isinstance(one, Taken) or identity(one) != key:
            continue
        if folded(one.chose) != folded(choice.chose):
            raise Refusal(
                "owner-word-ambiguous",
                f"the same reply already gave decision {one.id} a different choice",
                f"lem decisions list {task.slug} shows the choice. "
                "Use a new reply for a correction",
            )
        return one
    return None


def group(question: Question) -> bool:
    """Whether the question offers to keep the first settings."""
    return question.block == "question-multi" and not {ALL, BOTH}.isdisjoint(
        map(folded, question.options)
    )


def complete(question: Question, options: frozenset[str]) -> bool:
    """The recommended Keep and one alternative per setting, omitting careful on Keep both."""
    keep = folded(question.recommended or "")
    names = set(LABELS)
    if keep == BOTH:
        names.remove(marks.CAREFUL)
    alternatives = (options.intersection(LABELS[name]) for name in names)
    return (
        keep in {ALL, BOTH}
        and keep in options
        and len(question.options) == len(options) == len(names) + 1
        and all(len(pair) == 1 for pair in alternatives)
    )


def quote(
    question: Question, selected: tuple[str, ...], what: str, chose: str
) -> str | None:
    """The pick that proves this setting, or None for a missing or contradictory choice."""
    options = frozenset(map(folded, question.options))
    picks = {folded(label): label for label in selected}
    if not picks or not options.issuperset(picks) or not complete(question, options):
        return None
    pair = LABELS[what]
    changes = options.intersection(pair)
    if not changes or chose not in pair:
        return None
    change = next(iter(changes))
    if chose == change:
        return picks.get(change)
    return None if change in picks else selected[0]
