"""The task's decisions in the body of the one commit a squash makes, one line each, so that the
base's history keeps them after the prune folds the task's record.

A decision taken by a level of the ladder names what was asked, what was chosen, who chose it
and why (`forge_reason.py`), and for one in the owner's name his word: its quote, channel and
time, each answer once (`same_answer.py`); a criterion's change names the criterion and both
texts; a stop at the circuit breaker names what stopped. A task with no decision adds no lines.

Beside them, one line names who gave the merge its word and how (`merged_by`): the owner's
quoted sentence or reply and its time in UTC, marked as his standing word where he typed it in a
session that holds no task, or the rule Lem merged by. His whole message stays in the record.
The pull request's text takes the same line after the merge (`app/landing/merge_notes.py`).
"""

import json
from typing import TYPE_CHECKING

from lem.model.decisions import experts
from lem.model.landing import forge_reason, same_answer
from lem.model.landing.green_words import counted_by, reason
from lem.records.decisions import Breaker, CriterionChanged, Taken
from lem.records.owner_word import shown

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.decisions import Decision
    from lem.records.landing.merge import Merger, Via
    from lem.records.owner_word import OwnerWord

# The line of a merge by Lem's own rule: the merge agent's.
MERGER = "Merged by Lem: the merge agent's read says merge."
# The line of a merge in the owner's name whose word Lem did not keep: one before this release.
BEFORE = "Merged on the owner's word, given before Lem kept his words."

HEADING = "Decisions of the task:"
TEXT = json.JSONEncoder(ensure_ascii=False)


def quoted(text: str | None) -> str:
    """The stored text in quotes, with line breaks escaped and other Unicode left readable."""
    encoded = TEXT.encode(text or "")
    return encoded.translate(
        {ord("\x85"): r"\u0085", ord("\u2028"): r"\u2028", ord("\u2029"): r"\u2029"},
    )


def texts_of(change: CriterionChanged) -> str:
    """The criterion's texts a change names: the one it had and the one it has, or the one
    it added or removed."""
    was = quoted(change.was)
    now = quoted(change.now)
    if change.how == "changed":
        return f"{was} is now {now}"
    if change.how == "added":
        return now
    return was


def changed(change: CriterionChanged) -> str:
    """One criterion's change, with its texts, and why."""
    named = f"criterion {change.criterion} {change.how}"
    return f"- {named}: {texts_of(change)}. {reason(change.why)}."


def who_of(decision: Taken) -> str:
    """Who took a decision, the experts counted by their answers, and marked when two answers
    or more all name one known model family."""
    who = counted_by(decision)
    families = {answer.family for answer in decision.answered}
    several = decision.by == experts.LEVEL and len(decision.answered) > 1
    if several and len(families) == 1 and experts.UNKNOWN not in families:
        return f"{who} of one model family"
    return who


def line(decision: Decision, shown: str | None = None) -> str:
    """One decision of the record as a line of the commit's body, its proof as `shown` gives
    it (the short line of its proof by default, `same_answer.proofs` in a list)."""
    if isinstance(decision, Taken):
        why = reason(forge_reason.of(decision))
        who = (
            "the lead's unsettled pick"
            if decision.unsettled
            else f"by {who_of(decision)}"
        )
        said = f'- {decision.what}: "{decision.chose}", {who}. {why}.'
        return said + same_answer.labeled(decision, shown)
    if isinstance(decision, Breaker):
        return f"- the build stopped at breaker {decision.id}: {reason(decision.what)}."
    return changed(decision)


def block(decisions: tuple[Decision, ...]) -> str | None:
    """The part of the commit's body that lists the decisions, or None when there are none."""
    if not decisions:
        return None
    shown = same_answer.proofs(decisions)
    return "\n".join((HEADING, *map(line, decisions, shown, strict=True)))


def merged_by(
    who: tuple[Merger, Via], proof: OwnerWord | None, approved: Moment | None
) -> str | None:
    """The line of who gave the merge its word and how: `who` merged and through what, the
    owner's word it went on (`proof`), and the moment of his approval on record (`approved`),
    which names an approval granted before Lem kept his words. None for a merge someone made
    on GitHub, which Lem did not make."""
    by, via = who
    if via == "github":
        return None
    if by == "merger":
        return MERGER
    if proof is not None:
        return owner_line(via, proof)
    if approved is None:
        return BEFORE
    return (
        f"Merged by Lem on the owner's approval of {shown(approved)}, given before Lem kept "
        "his words."
    )


def owner_line(via: Via, proof: OwnerWord) -> str:
    """The line of a merge on the owner's word that Lem kept: his approval on record, which
    the board's server carried out, or his own word for the call."""
    said = proof.line()
    if via == "server":
        return f"Merged by Lem on the owner's approval: {said}"
    return f"Merged on the owner's word: {said}"
