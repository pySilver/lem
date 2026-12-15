"""The files of the reviewer's items, `backlog/` of the state folder, and of the items the owner's
Keep writes: an item's name, taken from its title or, for a pass, from its proposal's name; the
names already taken; and the path a record keeps of one.

A pass names the path of its item before the item exists: the owner's Keep writes it there
(`docs/plans/2026-12-13-periodic-review-one-message.md`, decision 2). So a name that a day record
gives in a `passed` or a `dropped` entry is taken, whether a file is there or not. The Keep writes
into the backlog folder of the checkout, `docs/backlog`, the one place the board counts, so a kept
item is an ordinary item of the backlog (`docs/plans/2026-12-14-backlog-counts-only-its-folder.md`,
decision 4). A pass's record names `.lem/state/backlog/NAME`, the path the release before reads
(`planning.py`): its Keep writes `NAME` into the backlog folder all the same (`kept_path`).
"""

import re
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

from lem.addons.proposals import days, heads
from lem.model.landing.polish import BACKLOG
from lem.model.task.claim import ENDED
from lem.store import reviewer_items, tasks

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.addons.proposals.names import Named
    from lem.records.task import Task

file_of = reviewer_items.file_of


def slug_of(title: str) -> str:
    """The stem of an item's file name: the title's words in lower case, joined by hyphens."""
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def stem_of(named: Named) -> str:
    """The stem of the name of a pass's item: `proposal-KIND-DAY-N`."""
    day = named.day.isoformat()
    return f"proposal-{named.kind}-{day}-{named.number}"


def free_name(stem: str, taken: set[str]) -> str:
    """`STEM.md`, or `STEM-2.md`, `STEM-3.md` when that is taken; the name is taken now."""
    name, suffix = f"{stem}.md", 1
    while name in taken:
        suffix += 1
        name = f"{stem}-{suffix}.md"
    taken.add(name)
    return name


def taken_names(folder: Path) -> set[str]:
    """The names on disk, held by tasks (including items a merge retry can remove), or given
    by a day record of the state folder to a pass or a drop."""
    written = {path.name for path in folder.glob("*.md")}
    claimed = {Path(path).name for path, _ in claims_of(folder.parent)}
    return written | claimed | recorded_names(folder.parent)


def recorded_names(state: Path) -> set[str]:
    """The name of each item that a day record of `state` gives in `passed` or `dropped`."""
    return {
        Path(entry.item_path).name
        for _, _, record in days.every(state)
        for entry in (*record.passed, *record.dropped)
    }


def backlog_heads(folder: Path) -> dict[Path, heads.Head]:
    """Read the head of each Markdown file of `folder`: the reviewer's backlog, or the backlog
    folder of the checkout."""
    return {path: heads.read(path) for path in sorted(folder.glob("*.md"))}


def claims_of(state: Path) -> Iterator[tuple[str, Task]]:
    """Each reviewer item a task that has not ended holds, with that task."""
    checkout = state.parent.parent
    for record in tasks.every(state):
        task = record.task
        path = reviewer_items.relative(checkout, task.backlog_item or "")
        if path is not None and task.status not in ENDED:
            yield path, task


def recorded(name: str) -> str:
    """The path a record keeps of the reviewer's item `name`: `.lem/state/backlog/NAME`."""
    return (reviewer_items.FROM_CHECKOUT / name).as_posix()


def in_folder(path: str) -> bool:
    """Whether the path from the checkout `path` is an item of the backlog folder."""
    return PurePosixPath(path).parent == PurePosixPath(BACKLOG)


def kept_path(path: str) -> str:
    """The path from the checkout of the item the owner's Keep writes for a pass whose record
    names `path`: the file of that name in the backlog folder, `docs/backlog/NAME`."""
    return f"{BACKLOG}/{Path(path).name}"


def item_file(state: Path, path: str) -> Path:
    """The file of the item a record of `state` names at `path`: in the backlog folder of the
    checkout for a path there, as the owner's Keep writes one; else in the reviewer's folder of
    `state`, as release 0.4.34 kept one until its move (`kept_moved.py`) and the release before
    filed one."""
    if in_folder(path):
        return state.parent.parent / BACKLOG / Path(path).name
    return file_of(state, path)
