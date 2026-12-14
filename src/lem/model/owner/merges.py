"""The rows of an open pull request whose merge waits for the owner (`board_model.waits_of` on
`main`), by the rule of who takes a due step (`model/owner/due.py`): the merge review that calls
him first, when the merge agent's read calls him, then his merge, which says whether the forge
calls the request conflicting."""

from typing import TYPE_CHECKING

from lem.model.landing import merge_approval, merge_why, taker
from lem.model.owner import due, merge_calls, merging
from lem.model.owner.looks import Row
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.owner.looks import Look, Rows
    from lem.records.landing.propose import MergeRead

# The key of the row of the question of what to repair, which the Inbox stores under the kind
# `merge` with the tip, so that the release before reads it
# (`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, decision 10 of the
# task): its own key tells it from the merge question of that tip (`asked_for.repair_put`).
REPAIR_KEY = "repair:{slug}"


def repair_key(slug: str) -> str:
    """The key of the row of the question of what to repair of the task `slug`."""
    return REPAIR_KEY.format(slug=slug)


def merge_rows(look: Look) -> Rows:
    """The merge review that calls the owner, and the merge that waits for him."""
    record = look.record
    if due.actor_of(look) != taker.OWNER:
        return ()
    merge = merge_row(look)
    read = merge_calls.calling(look)
    if read is None:
        return (merge,)
    reads = (record.landing or Landing()).reads
    return (review_row(record.task.slug, read, reads), merge)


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
        since=task.since if intent is None else intent.at,
        conflict=look.conflict,
        base_tree=look.basis.tree,
        read_after_refusal=look.read_after_refusal,
        approval=None if answer.approval is None else answer.why,
        why=why,
    )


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
