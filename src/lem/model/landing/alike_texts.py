"""The items Jev names as the same defect, with what the agent reads of an item another open
task's branch adds: that task and the item's whole text as that branch's tip holds it, so that it
never reads that task's branch or worktree
(`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, criteria 5 and 6).

Inside the app such an item is keyed `SLUG:PATH` (`model/landing/elsewhere.py`); `file`'s refusal
names it by that key, which `--same` takes, and `alike` shows its path and its task apart.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing.elsewhere import parted

if TYPE_CHECKING:
    from lem.model.landing.alike import Alike
    from lem.model.landing.elsewhere import Elsewhere


def attached(
    found: tuple[Alike, ...], elsewhere: tuple[Elsewhere, ...]
) -> tuple[Alike, ...]:
    """Each item named, an item of another open branch (its path the key `SLUG:PATH`) with
    its task and its whole text."""
    by = {one.key: one for one in elsewhere}
    return tuple(with_text(one, by.get(one.path)) for one in found)


def with_text(one: Alike, other: Elsewhere | None) -> Alike:
    """The item with the task and the text of `other`, when it is an item of another open
    branch."""
    if other is None:
        return one
    return replace(one, task=other.task, text=other.text)


def apart(one: Alike) -> Alike:
    """The item as the agent reads it: its path with no task, which is a key of its own."""
    return replace(one, path=parted(one.path)[1])
