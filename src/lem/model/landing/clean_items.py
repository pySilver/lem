"""The backlog items a dropped or answered task's branch adds that never landed, named at its
cleanup so that the owner can keep one (`docs/plans/2026-11-29-builder-told-of-other-tasks.md`,
criterion 7 and task 3).

An item never landed when the branch adds it (absent at the merge base, present at the tip) and
origin's base, at its tip as last fetched, does not hold its text at that path: an item that
another task landed meanwhile with the same text, by a squash too, is held, and a path the base
holds with another text is another defect of the same title, so the branch's item is named.
With no base there, no merge base says what the branch adds, so no item is named and the line
says why. The names are output only: the record keeps `Cleaned` as it was.
"""

from typing import TYPE_CHECKING

from msgspec.structs import asdict

from lem.records.base import Frozen
from lem.records.landing.merge import Cleaned

if TYPE_CHECKING:
    from lem.model.landing.clean import Sweep
    from lem.model.landing.world import World


class Unlanded(Frozen, frozen=True, kw_only=True):
    """The backlog items the branch adds that origin's `base` does not hold (`paths`), the ref
    that keeps them after the cleanup (`held_in`), or why none could be named (`unread`)."""

    held_in: str
    base: str
    paths: tuple[str, ...] = ()
    unread: str | None = None


class Outcome(Cleaned, frozen=True, kw_only=True):
    """What `lem land clean` prints: what went and what stayed, the items that never
    landed, absent for a landed task or a branch that adds none, and the line on the
    untracked backlog item a landed task started from (`backlog_line`,
    `model/landing/item_leaves.py`), absent when there is nothing to tell."""

    unlanded: Unlanded | None = None
    backlog_line: str | None = None


def given(
    cleaned: Cleaned, unlanded: Unlanded | None, backlog_line: str | None = None
) -> Outcome:
    """What `lem land clean` prints: the record's `cleaned`, and the items that never landed
    and the line on the task's own item beside it."""
    return Outcome(**asdict(cleaned), unlanded=unlanded, backlog_line=backlog_line)


def holder(world: World, sweep: Sweep) -> str | None:
    """The ref that keeps the branch's commits after the cleanup: the local branch when it
    stays, its tip when it goes (a base holds it then), origin's copy when only that is here;
    None when this machine has no branch of the task."""
    if world.local is not None:
        return world.local if sweep.branch else world.branch
    if world.remote is not None:
        return f"origin/{world.branch}"
    return None


def lost(at_tip: bytes | None, at_since: bytes | None, at_base: bytes | None) -> bool:
    """Whether a file the branch has at its tip is one it adds (absent at the merge base) and
    whose text origin's base does not hold at the same path."""
    return at_tip is not None and at_since is None and at_base != at_tip


def said(unlanded: Unlanded | None) -> str | None:
    """The line for the owner: each item that never landed and the way to keep one, or why
    none could be named; None when there is nothing to say."""
    if unlanded is None:
        return None
    held = unlanded.held_in
    if unlanded.unread is not None:
        return (
            f"Lem names no backlog item that {held} adds: {unlanded.unread}; "
            f"{held} keeps its commits"
        )
    if not unlanded.paths:
        return None
    named = ", ".join(unlanded.paths)
    return (
        f"{held} adds backlog items that origin/{unlanded.base} does not hold: {named}; "
        f"the owner keeps one with git restore --source {held} -- PATH in a checkout of "
        "the base, and a commit"
    )
