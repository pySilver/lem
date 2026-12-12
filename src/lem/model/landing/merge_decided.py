"""The task's decisions in the body of the one commit a squash makes, one line each, so that the
base's history keeps them after the prune folds the task's record (amendment A2 of the rebuild's
roadmap, 2026-11-25).

A decision taken by a level of the ladder names what was asked, what was chosen, who chose it and
why, and for one in the owner's name his word as Lem kept it, his whole message too
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 3, criterion 7); a
criterion's change names the criterion and both texts; a stop at the circuit breaker names
what stopped. A task with no decision adds no lines.

Beside them, one line names who gave the merge its word and how (`merged_by`;
`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 2, criteria 2, 5 and
10): the owner's quoted sentence or reply, his whole message and its time in UTC, marked as his
standing word where he typed it in a session that holds no task, or the rule Lem merged by. The
pull request's text takes the same line after the merge (`app/landing/merge_notes.py`).
"""

import json
from typing import TYPE_CHECKING

from lem.model.landing.green_words import reason, taken_by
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


def line(decision: Decision) -> str:
    """One decision of the record as a line of the commit's body."""
    if isinstance(decision, Taken):
        why = reason(decision.why)
        who = (
            "the lead's unsettled pick"
            if decision.unsettled
            else f"by {taken_by(decision)}"
        )
        said = f'- {decision.what}: "{decision.chose}", {who}. {why}.'
        proof = decision.proof
        return said if proof is None else f"{said} His word: {proof.line()}"
    if isinstance(decision, Breaker):
        return f"- the build stopped at breaker {decision.id}: {reason(decision.what)}."
    return changed(decision)


def block(decisions: tuple[Decision, ...]) -> str | None:
    """The part of the commit's body that lists the decisions, or None when there are none."""
    if not decisions:
        return None
    return "\n".join((HEADING, *map(line, decisions)))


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
