"""The rows of an open pull request whose merge waits for the owner (`board_model.waits_of` on
`main`), by the rule of who takes a due step (`model/owner/due.py`): the merge review that calls
him first, when the merge agent's read calls him, then his merge, which says whether the forge
calls the request conflicting.

While his repair at the merge call of the proposed tip has not ended, no merge of that tip waits
for him (`merging.repairing`): the one row is the question of what to repair, while the repair
has no words of his, and none while its builder works. Once its builder ended with no commit,
his merge row comes back with the moment of that end as its `since`, so that the Inbox sends his
merge question again in place of the one before, also when the builder's reason is the one it
gave last time.

While a block stops the task for his word (`waits_for.stop_of`), his merge row goes, since Lem's
merge refuses it; a merge call with no reply keeps its row, and the merge review keeps its own.
"""

from typing import TYPE_CHECKING

from lem.model.landing import merge_approval, merge_why, owner_repair, taker, waits_for
from lem.model.owner import due, merge_calls, merging
from lem.model.owner.looks import Row
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.owner.looks import Look, Rows
    from lem.records.base import Moment
    from lem.records.landing.propose import MergeRead
    from lem.records.landing.repair import OwnerRepair

# The key of the row of the question of what to repair, which the Inbox stores under the kind
# `merge` with the tip, so that the release before reads it: its own key tells it from the merge
# question of that tip (`asked_for.repair_put`).
REPAIR_KEY = "repair:{slug}"


def repair_key(slug: str) -> str:
    """The key of the row of the question of what to repair of the task `slug`."""
    return REPAIR_KEY.format(slug=slug)


def merge_rows(look: Look) -> Rows:
    """The merge review that calls the owner, and the merge that waits for him, but no merge
    while a block stops the task (`waits_for.stop_of`) and no merge call waits for its reply;
    in their place, the question of what to repair while his repair of the proposed tip waits
    for it."""
    record = look.record
    repair = merging.repairing(look)
    if repair is not None:
        return (repair_row(look, repair),) if repair.what is None else ()
    if due.actor_of(look) != taker.OWNER:
        return ()
    merge = offered(look)
    read = merge_calls.calling(look)
    if read is None:
        return merge
    reads = (record.landing or Landing()).reads
    return (review_row(record.task.slug, read, reads), *merge)


def offered(look: Look) -> Rows:
    """His merge row (`merge_row`), but none while a block stops the task for his word
    (`waits_for.stop_of`) and no merge call waits for its reply: Lem's merge refuses it then."""
    record = look.record
    intent = (record.landing or Landing()).intent
    if intent is None and waits_for.stop_of(record.task) is not None:
        return ()
    return (merge_row(look),)


def owner_called(look: Look) -> MergeRead | None:
    """The read that calls the owner on a merge that waits for him, the one his merge review
    row shows: the read whose tip the explainer page explains (`model/landing/explainer.py`)."""
    if due.actor_of(look) != taker.OWNER:
        return None
    return merge_calls.calling(look)


def merge_row(look: Look) -> Row:
    """His merge of the pull request, or his check of an unresolved call, with why his
    approval on record does not stand now, when it does not (`merge_approval.stands`), and,
    for a task he said he reviews, why the merge is his (`merging.owner_reason`), on the row
    he acts on."""
    task = look.record.task
    intent = (look.record.landing or Landing()).intent
    key = f"merge:{task.slug}"
    answer = merge_approval.stands(look.record)
    why = None if task.owner_review is None else merging.owner_reason(look)
    return Row(
        kind="merge",
        key=key,
        task=task.slug,
        since=merge_since(look) if intent is None else intent.at,
        conflict=look.conflict,
        base_tree=look.basis.tree,
        read_after_refusal=look.read_after_refusal,
        approval=None if answer.approval is None else answer.why,
        why=why,
    )


def merge_since(look: Look) -> Moment:
    """The moment his merge row waits since, with no merge call on record: the task's, or,
    once the builder of his repair of the proposed tip ended with no commit, the moment of
    that end when it is later."""
    landing = look.record.landing or Landing()
    since = look.record.task.since
    found = owner_repair.ended(landing)
    if found is None or found.ended is None:
        return since
    return max(since, found.ended.at)


def repair_row(look: Look, repair: OwnerRepair) -> Row:
    """The question of what to repair, after his Repair with no note on the merge question of
    the tip `repair.tip`: a row of the kind `merge` with its own key (`repair_key`), which the
    Inbox stores under that kind with the tip, since the moment of his Repair."""
    slug = look.record.task.slug
    return Row(kind="merge", key=repair_key(slug), task=slug, since=repair.at)


def review_row(slug: str, read: MergeRead, reads: tuple[MergeRead, ...]) -> Row:
    """The merge review that calls him, with the read's why (of a call, the merge agent's
    reason, never its sentence on a moved base: `merge_why.shown`, `reads` the landing's) and
    tip."""
    key = f"review:{slug}"
    return Row(
        kind="review",
        key=key,
        task=slug,
        since=read.at,
        why=merge_why.shown(read, reads),
        tip=read.tip,
    )
