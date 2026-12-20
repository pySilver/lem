"""The reason of a decision as text for the forge shows it: the pull request, the squash commit,
the merge page and the plan's message in the owner's Inbox.

A session fills a reason with the owner's typed words at times, so a reason that holds his
proof's message beyond the quote shows a fixed reason in its place: a sentence of his message
other than the quote in it, or a reason that is a part of his message and more than the quote.
Both compare folded as a quote compares (`sentences.folded`), each part whole at word edges.
The decision, its choice and its proof stay; the task's record keeps his reason as it is.
"""

import re
from typing import TYPE_CHECKING

from lem.model.owner.sentences import folded, sentences
from lem.model.task import again_task

if TYPE_CHECKING:
    from lem.records.decisions import Taken
    from lem.records.owner_word import OwnerWord

# The reason shown in place of one that holds his message.
KEPT = "his reason stays in the task's record."


def of(decision: Taken) -> str:
    """The reason `decision` shows in text for the forge: its own (`again_task.why_of`), or
    `KEPT` when it holds the message of its proof beyond the quote."""
    why = again_task.why_of(decision)
    proof = decision.proof
    if proof is not None and holds(why, proof):
        return KEPT
    return why


def holds(why: str, proof: OwnerWord) -> bool:
    """Whether the reason `why` holds words of the proof's message beyond its quote."""
    # A question such as "Careful?" can be part of the very option he picked.
    # Both forms repeat only the quote the proof already shows.
    labels = {proof.quote, f"his answer: {proof.quote}"}
    if proof.source == "reply" and why in labels:
        return False
    reason = folded(why)
    quote = folded(proof.quote)
    if not reason:
        return False
    told = {folded(one) for one in sentences(proof.message)}
    if any(within(one, reason) for one in told - {"", quote}):
        return True
    return within(reason, folded(proof.message)) and reason not in quote


def within(part: str, text: str) -> bool:
    """Whether `part` is in `text` whole: it starts and ends at a word's edge."""
    return re.search(rf"(?<!\w){re.escape(part)}(?!\w)", text) is not None
