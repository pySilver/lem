"""The tip the owner's merge answer to a stopped review may send to the forge."""

from datetime import date
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import backlog, item_carry
from lem.kernel.errors import Refusal
from lem.model.landing import items, stop_merged

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.model.landing.filing_place import Write
    from lem.records.base import Sha
    from lem.records.landing.review import Reviewed

STALE = "stale-tip"
REPAIR = "the owner runs lem land answer {slug} --round {round} repair for a new review"


def repair(context: Context, number: int, why: str) -> Refusal:
    """The refusal of a branch the owner has to send through checks and review again."""
    return Refusal(
        STALE, why, REPAIR.format(slug=context.record.task.slug, round=number)
    )


def refused(context: Context, review: Reviewed, number: int) -> Refusal | None:
    """The answer covers the reviewed change, including the items for its findings."""
    world = context.world
    if world.tip == review.tip or only_items(context, review):
        return None
    return repair(
        context,
        number,
        f"the stopped review read {review.tip}, and the branch changed to {world.tip}",
    )


def only_items(context: Context, review: Reviewed) -> bool:
    """A retry may take the exact backlog additions of the round, including after a hook refusal.

    The manual commit is not a recorded filing. The checks and review run again on it.
    """
    git, worktree = context.ports.git, context.worktree
    tip = context.world.tip
    if tip is None or git.tip(worktree, review.tip) is None:
        return False
    span = (review.tip, tip)
    changed = frozenset(git.diff_stat(worktree, *span).paths)
    if not changed or not item_carry.chain(git, worktree, span, changed):
        return False
    return items_written(context, review, tip, changed)


def items_written(
    context: Context, review: Reviewed, tip: Sha, changed: frozenset[str]
) -> bool:
    """Recreate the round's item names and compare each added file to its exact text."""
    git, worktree = context.ports.git, context.worktree
    shelf = backlog.shelf(git, worktree, review.tip)
    shelf = replace(shelf, taken=shelf.taken - changed)
    placed = stop_merged.placed(context.record, review, shelf, "")
    expected = {write.path: write for write in placed.writes}
    return changed.issubset(expected) and all(
        same_item(git.show(worktree, tip, path), expected[path]) for path in changed
    )


def same_item(body: bytes | None, write: Write) -> bool:
    """The date comes from the item, so a builder can commit it on a later day."""
    if body is None:
        return False
    front, _ = items.front_of(body.decode("utf-8", errors="replace"))
    try:
        added = date.fromisoformat(front.get("added", "")).isoformat()
    except ValueError:
        return False
    expected = replace(write, written=replace(write.written, added=added))
    return body == expected.text.encode()


def committed(context: Context, tip: Sha, writes: tuple[Write, ...]) -> None:
    """The commit after the gate must add only the exact backlog items Lem wrote."""
    before = context.world.tip
    if before is not None:
        span = (before, tip)
        git, worktree = context.ports.git, context.worktree
        paths = frozenset(write.path for write in writes)
        if item_carry.chain(git, worktree, span, paths) == span and all(
            git.show(worktree, tip, write.path) == write.text.encode()
            for write in writes
        ):
            return
    raise repair(
        context,
        writes[0].round,
        f"the branch changed while Lem committed the backlog items at {tip}",
    )
