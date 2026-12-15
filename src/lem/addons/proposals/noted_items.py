"""The items the owner's notes of a told thread find their proposal in: each item of the backlog
folder of the checkout, `docs/backlog`, where his Keep writes one, then each reviewer's item of the
state folder that is no copy of a kept item
(`docs/plans/2026-12-14-backlog-counts-only-its-folder.md`, decisions 5 and 6).

For one release his Keep also writes the same item into `.lem/state/backlog/` by its name, so that
the release before still reads the kept cause as there. This release reads that copy nowhere: a
file of the reviewer's folder whose name is the name of an item a kept finding of
`review/findings.json` names in the backlog folder is the copy, and is left out. A kept finding of
an earlier build names its item in the reviewer's folder, and that item is read as before.
"""

from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

from lem.addons.proposals import item_files, review_findings
from lem.model.landing.polish import BACKLOG
from lem.model.task.claim import ENDED
from lem.store import reviewer_items, tasks

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.addons.proposals import heads
    from lem.records.task import Task


def in_folder(path: str) -> bool:
    """Whether the path from the checkout `path` is an item of the backlog folder."""
    return PurePosixPath(path).parent == PurePosixPath(BACKLOG)


def copies(state: Path) -> frozenset[str]:
    """The file names of the copies the owner's Keep wrote into the reviewer's folder of
    `state`: the name of each item a kept finding names in the backlog folder."""
    found = review_findings.read(state).findings
    paths = (one.item_path for one in found if one.item_path)
    return frozenset(Path(path).name for path in paths if in_folder(path))


def item_heads(state: Path) -> dict[Path, heads.Head]:
    """The head of each item of the backlog folder of the checkout of `state`, then of each
    reviewer's item of `state` that is no copy of a kept item."""
    found = item_files.backlog_heads(state.parent.parent / BACKLOG)
    return found | reviewers(state)


def reviewers(state: Path) -> dict[Path, heads.Head]:
    """The head of each reviewer's item of `state` that is no copy of a kept item."""
    copied = copies(state)
    old = item_files.backlog_heads(state / reviewer_items.BACKLOG)
    return {path: old[path] for path in old if path.name not in copied}


def place_of(state: Path, entry: Path) -> str:
    """The path from the checkout of the item file `entry` that `item_heads` read: in the
    backlog folder, else in the reviewer's folder."""
    if entry.parent == state.parent.parent / BACKLOG:
        return f"{BACKLOG}/{entry.name}"
    return item_files.recorded(entry.name)


def holders(state: Path) -> Iterator[tuple[str, Task]]:
    """Each item a task of `state` that has not ended started from, by its path from the
    checkout, with that task: a reviewer's item, or an item of the backlog folder."""
    yield from item_files.claims_of(state)
    for record in tasks.every(state):
        task = record.task
        given = task.backlog_item or ""
        if in_folder(given) and task.status not in ENDED:
            yield f"{BACKLOG}/{PurePosixPath(given).name}", task
