"""Grant the owner's merge answer at the proposal, when the change he approved can be checked.
Require the pushed tip plus only proved filed items (`World.item_chain`) and the same contract.
Allow the named review's must-fix and only listed reasons, by whole key and count. Without a
list only the must-fix counts.

Give `merge_approval.granted` the review mark and count his answer saw so a later word holds it
even in the same second. The approval stands only once the merge agent's read of that tip says
merge, and a read that calls him holds it (`merge_approval_keys.merge_read`).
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
