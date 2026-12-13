"""The owner's approval of the merge that his answer "merge with the findings filed" gives, at the
proposal it judges (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 5; the
ladder's picks of design choices 2 and 3).

His answer is his word to merge, but no approval can stand before the proposal it judges, so the
answer keeps the tip it pushed, the criteria's contract mark of that moment and his word of that
moment that he reviews the task (`StopAnswer.tip`, `StopAnswer.contract`,
`StopAnswer.review_seen`), and `propose` grants his approval through the one writer
(`merge_approval.granted`), with the word his answer saw, so that a word after his answer holds
the approval (`merge_approval_keys.heard`), only for a proposal that is the change he answered:

- its tip is the pushed tip, or Git proves that only items Lem filed in this landing come after
  it (`World.item_chain`, the proof by which the checks and the review cover those items), so
  that no commit he did not see is in it;
- its contract mark is the one his answer kept, as a changed contract ends a standing approval
  (`merge_approval.judgment`);
- each reason it is not green is the `must-fix` of the review his answer names, by kind and
  subject (`green_review.identity`), or a reason on the list of reasons that the stop's
  question showed him (`StopAnswer.listed`, `stop_list.py`), by its whole key and as many times
  as the list has it (`merge_approval_keys.new`); an answer with no list, which only a build of
  `main` before the list writes, approves the must-fix only.

The approval keeps the number of his "who merges the task" decisions that his answer saw
(`StopAnswer.review_count`), so that a word of his after his answer holds it, also in the second
of Lem's own mark (`merge_approval_keys.heard`).

Any other proposal gets no approval from his answer: the merge agent reads it and calls him, as
for any request that is not green, with his answer on the record. The approval it gives stands
only once the merge agent's read of the proposed tip says merge, and a read that calls him holds
it (`merge_approval_keys.merge_read`).
"""

from typing import TYPE_CHECKING

from lem.model.landing import (
    green_review,
    merge_approval,
    merge_approval_keys,
    stop_merged,
)
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.propose import Proposed, ReasonKey, Standing
    from lem.records.landing.record import StopAnswer
    from lem.records.record import Record

# His act, as the approval names it: his answer to the stop.
VIA = merge_approval_keys.STOP_ANSWER


def seen(answer: StopAnswer, world: World) -> bool:
    """Whether the tip now is the tip his answer pushed, or that tip with only items Lem filed
    in this landing after it, as Git proved."""
    if answer.tip is None:
        return False
    if answer.tip == world.tip:
        return True
    chain = world.item_chain
    return answer.tip in chain and world.items_from(chain[0])


def reasons_held(
    keys: tuple[ReasonKey, ...] | None,
    subject: str,
    listed: tuple[ReasonKey, ...] | None,
) -> bool:
    """Whether the proposal has reasons, and each is the `must-fix` of the review `subject` or
    a reason of the stop's list `listed`; with no list, the must-fix only."""
    found = keys or ()
    others = tuple(
        key for key in found if (key.kind, key.subject) != ("must-fix", subject)
    )
    if not found:
        return False
    if listed is None:
        return not others
    return merge_approval_keys.new(listed, others) is None


def granted(record: Record, world: World, proposed: Proposed) -> Standing | None:
    """His approval of the proposal `proposed` from his answer "merge with the findings
    filed", when it is the change he answered, with the proof of his word that the answer
    took (`StopAnswer.proof`); else None."""
    landing = record.landing or Landing()
    answer = stop_merged.merged(landing)
    review = stop_merged.answered(landing)
    if answer is None or review is None or not seen(answer, world):
        return None
    if proposed.tip != world.tip or proposed.contract != answer.contract:
        return None
    subject = green_review.identity(review)
    if not reasons_held(proposed.reason_keys, subject, answer.listed):
        return None
    given = merge_approval.granted(
        proposed,
        (VIA, answer.proof),
        world.now,
        review_seen=answer.review_seen,
        review_count=answer.review_count,
    )
    return merge_approval.with_criteria(given, record.task)
