"""The owner's proof of each decision in one list of decisions that Lem writes for the forge: the
fold "Decided with the owner" of the pull request, the squash commit's body, the merge page and
the plan's message in his Inbox.

One answer of his shows its short line once in a list (`OwnerWord.line`). A later decision that
the same answer proves keeps its own line, and its proof names the first decision the answer
proved, by its `what`. Two proofs are one answer when their records are equal. A name tells one
line only when no other line of the list, with another proof, has it: then the later decision
shows the short line again.
"""

from typing import TYPE_CHECKING

from lem.records.decisions import Taken

if TYPE_CHECKING:
    from collections.abc import Sequence

    from lem.records.decisions import Decision
    from lem.records.owner_word import OwnerWord

# The label of the owner's proof in a decision's line.
LABEL = "The owner's word: "
# The proof of a decision whose answer a line before it in the list showed whole.
SAME = 'the same answer as for "{0}"'


def labeled(decision: Taken, shown: str | None) -> str:
    """The label and the owner's word after a decision's line: `shown`, else the short line of
    its proof; nothing for a decision with no proof."""
    proof = decision.proof
    if proof is None:
        return ""
    said = shown or proof.line()
    return f" {LABEL}{said}"


def proofs(decisions: Sequence[Decision]) -> tuple[str | None, ...]:
    """What each decision of one list shows after the label, in the list's order: the short
    line of its proof, the back reference to the first decision of the same answer, or None
    for a decision with no proof."""
    taken = tuple(one for one in decisions if isinstance(one, Taken))
    first: dict[OwnerWord, str] = {}
    return tuple(
        proof_of(one, taken, first) if isinstance(one, Taken) else None
        for one in decisions
    )


def proof_of(
    decision: Taken, taken: tuple[Taken, ...], first: dict[OwnerWord, str]
) -> str | None:
    """What `decision` shows after the label, the decisions of its list `taken` before it
    read: `first` keeps the name of the first decision that showed each answer whole."""
    proof = decision.proof
    if proof is None:
        return None
    named = first.get(proof)
    if named is None or shared(taken, named, proof):
        first.setdefault(proof, decision.what)
        return proof.line()
    return SAME.format(named)


def shared(taken: tuple[Taken, ...], what: str, proof: OwnerWord) -> bool:
    """Whether a decision of `taken` with another proof than `proof` has the name `what`."""
    named = (one for one in taken if one.what == what)
    return any(one.proof != proof for one in named)
