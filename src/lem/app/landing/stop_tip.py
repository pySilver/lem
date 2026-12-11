"""The tip the owner's merge answer to a stopped review may send to the forge."""

from datetime import date
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import backlog, item_carry
from lem.kernel.errors import Refusal
from lem.model.landing import items, stop_merged

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.model.landing.filing_place import Write
    from lem.ports.git import Git
    from lem.records.base import Sha
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

STALE = "stale-tip"
REPAIR = (
    "the owner runs lem land answer {slug} --round {round} repair --typed SENTENCE|--reply ID "
    "for a new review"
)


def repair(context: Context, number: int, why: str) -> Refusal:
    """The refusal of a branch the owner has to send through checks and review again."""
    return Refusal(
        STALE, why, REPAIR.format(slug=context.record.task.slug, round=number)
    )


def refused(context: Context, review: Reviewed, number: int) -> Refusal | None:
    """The answer covers the reviewed change, including the items for its findings."""
    world = context.world
    if world.tip == review.tip or written_paths(
        context.ports.git, context.worktree, context.record, (review, world.tip)
    ):
        return None
    return repair(
        context,
        number,
        f"the stopped review read {review.tip}, and the branch changed to {world.tip}",
    )


def written_paths(
    git: Git,
    worktree: Path,
    record: Record,
    review_to_tip: tuple[Reviewed, Sha | None],
    *,
    allow_empty: bool = False,
) -> tuple[str, ...]:
    """The backlog paths only when the tip adds the exact items of the stopped round.

    A builder can commit them after a hook refusal. Merge can retry that exact commit,
    and Repair names the items the builder removes as it fixes the findings. Only Repair
    accepts empty commits in the chain.
    """
    review, tip = review_to_tip
    if tip is None or tip == review.tip:
        return ()
    if git.tip(worktree, review.tip) is None:
        return ()
    span = (review.tip, tip)
    changed = frozenset(git.diff_stat(worktree, *span).paths)
    if not changed or not item_carry.chain(
        git, worktree, span, changed, allow_empty=allow_empty
    ):
        return ()
    matching = tuple(
        write.path
        for write in expected(git, worktree, record, review, changed)
        if write.path in changed
        and same_item(git.show(worktree, tip, write.path), write)
    )
    return matching if changed.issubset(matching) else ()


def expected(
    git: Git, worktree: Path, record: Record, review: Reviewed, changed: frozenset[str]
) -> tuple[Write, ...]:
    """Recreate the items the round would add to the reviewed tip."""
    shelf = backlog.shelf(git, worktree, review.tip)
    shelf = replace(shelf, taken=shelf.taken - changed)
    return stop_merged.placed(record, review, shelf, "").writes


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
