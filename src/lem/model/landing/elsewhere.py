"""The items another open task's branch adds to the backlog folder, which count as open items
before an agent files one (`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, criterion 6).

An item is the task that adds it and its path: two tasks can name two defects of one title by the
same file, so an item of another branch is never folded into an item of the own tip or of a
third branch at the same path. Where a path is a key inside the app (Jev's candidate and its
score, the shelf of `file`, `--same`, a review's `open`), such an item is keyed `SLUG:PATH`; what
the agent reads shows the path and the task apart. A task's slug holds no `/`, and a path of the
backlog folder holds one before any `:`, so a key tells which it is. Once that task lands the
item, the tip holds it by its path, and a key `SLUG:PATH` recorded before reads as that path
(`model/landing/holders.py`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing.items import BacklogItem
from lem.model.landing.propose_facts import Filing
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.records.landing.review import Filed

JOIN = ":"


class Elsewhere(Frozen, frozen=True, kw_only=True):
    """An item another open task's branch adds: the task, the item as that branch's tip holds
    it, and its whole text there, so that the agent reads it from Lem and never from that
    task's branch or worktree."""

    task: str
    entry: BacklogItem
    text: str

    @property
    def key(self) -> str:
        """The item's key inside the app: `SLUG:PATH`."""
        return key_of(self.task, self.entry.path)

    def keyed(self) -> BacklogItem:
        """The item under its key, as Jev and the shelf of `file` take it."""
        return replace(self.entry, path=self.key)

    def head(self) -> Filing:
        """The item's head as a proposal reads it: its path, title and `worth`, and the
        task whose branch adds it."""
        entry = self.entry
        return Filing(
            path=entry.path, title=entry.title, worth=entry.worth, task=self.task
        )


def key_of(task: str | None, path: str) -> str:
    """The key of the item at `path`: `SLUG:PATH` for an item another task's branch adds,
    the path alone for an item of the own tip."""
    return f"{task}{JOIN}{path}" if task else path


def parted(key: str) -> tuple[str | None, str]:
    """The task and the path of a key; no task for a path of the own tip."""
    task, joined, path = key.partition(JOIN)
    if not joined or not task or "/" in task:
        return None, key
    return task, path


def filed_key(filed: Filed) -> str | None:
    """The key of the item a finding was filed as or held by, None when it has none."""
    if filed.path is None:
        return None
    return key_of(filed.task, filed.path)


def keys(found: Iterable[Elsewhere]) -> frozenset[str]:
    """The key of each item."""
    return frozenset(one.key for one in found)


def paths_of(held: Iterable[str]) -> frozenset[str]:
    """The path of each key, with no task."""
    return frozenset(parted(key)[1] for key in held)


def shown(key: str) -> str:
    """A key as a line for a person names it: the path in backquotes, and the task whose
    branch adds it."""
    task, path = parted(key)
    if task is None:
        return f"`{path}`"
    return f"`{path}`, which the branch of task {task} adds"
