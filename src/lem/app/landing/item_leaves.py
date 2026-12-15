"""The step of `lem land clean` on the backlog item a landed task started from, when git does not
track it in the main checkout: it goes when nobody changed it since the open
(`model/landing/item_leaves.py` decides;
`docs/plans/2026-12-15-untracked-item-leaves-with-its-task.md`, task 2).

The facts are read before the removal, and the bytes once more after it: the item is first moved
aside to `.NAME.removing` in its own folder (one rename on one disk, a name the board's Backlog
does not list), its bytes are compared with the copy the open kept (`item-at-open.md`), and it is
deleted only when they are equal. Else it is linked back to its path (`os.link`, which fails when
a new file is at the path, so a save after the move stays); a way back that fails leaves
`.NAME.removing` with the owner's edit in it, and the line names it. No bytes are deleted that
were not compared.

An item that stays is no refusal, nor is a move aside, the read after it, a delete or a link the
file system refuses: the cleanup ends as it would, and the step gives the line for the task's
journal, or None when there is nothing worth telling. A read of the facts before the move that
fails (git's index, the records, or bytes refused for another reason than their absence) raises,
and the cleanup stays due.
"""

import os
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.tasks import item_at_open
from lem.model.landing import item_leaves
from lem.model.task import claim
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context


def step(context: Context) -> str | None:
    """Remove the task's item when it goes, and say what became of it; None when there is
    nothing worth telling."""
    read = facts(context)
    if read is None:
        return None
    decided = item_leaves.decide(read)
    if isinstance(decided, item_leaves.Stays):
        why = decided.why
        return None if why is None else item_leaves.said(decided.path, why)
    why = removed(context.workspace.checkout, decided.path, decided.body)
    return item_leaves.said(decided.path, why)


def facts(context: Context) -> item_leaves.Facts | None:
    """What the decision reads, before the cleanup acts; the checkout and the other records
    only for a landed task with a copy. None for a task with no item."""
    task = context.record.task
    path = task.backlog_item
    if path is None:
        return None
    at_open = bytes_at(context.folder / item_at_open.NAME)
    first = item_leaves.Facts(
        status=task.status,
        path=path,
        at_open=at_open,
        on_disk=None,
        itself=False,
        tracked=False,
        holders=(),
    )
    if task.status != item_leaves.LANDED or at_open is None:
        return first
    return in_checkout(context, first)


def in_checkout(context: Context, first: item_leaves.Facts) -> item_leaves.Facts:
    """`first` with the facts of the main checkout: whether the path is an item of the backlog
    folder that resolves to itself, its bytes, whether git tracks it, and the other holders."""
    checkout, path = context.workspace.checkout, first.path
    if not item_at_open.candidate(checkout, path):
        return first
    on_disk = bytes_at(checkout / path)
    tracked = on_disk is not None and context.ports.git.tracked(checkout, path)
    return replace(
        first,
        on_disk=on_disk,
        itself=True,
        tracked=tracked,
        holders=holders_of(context),
    )


def holders_of(context: Context) -> tuple[str, ...]:
    """The item of each other task that has not ended (`claim.ENDED`)."""
    slug = context.record.task.slug
    return tuple(
        record.task.backlog_item
        for record in tasks.every(context.workspace.state)
        if record.task.slug != slug
        and record.task.status not in claim.ENDED
        and record.task.backlog_item is not None
    )


def bytes_at(path: Path) -> bytes | None:
    """The bytes of the file at `path`, None when there is none."""
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def aside_of(path: str) -> str:
    """The name the item at `path` takes while it is compared: `.NAME.removing` beside it."""
    named = PurePosixPath(path)
    return str(named.with_name(f".{named.name}.removing"))


def removed(checkout: Path, path: str, body: bytes) -> str | None:
    """Move the item at `path` aside, compare its bytes with `body`, and delete it when they
    are equal; why it stays, or None when it went."""
    aside = aside_of(path)
    if os.path.lexists(checkout / aside):
        return f"{aside} is in the way of its move aside"
    try:
        (checkout / path).rename(checkout / aside)
    except OSError as error:
        return refused("its move aside", error)
    return compared(checkout, (path, aside), body)


def compared(checkout: Path, paths: tuple[str, str], body: bytes) -> str | None:
    """Delete the moved item when its bytes are `body`; else put it back."""
    aside = paths[1]
    try:
        moved = (checkout / aside).read_bytes()
    except OSError as error:
        return back(checkout, paths, refused(f"the read of {aside}", error))
    if moved != body:
        return back(checkout, paths, item_leaves.CHANGED)
    try:
        (checkout / aside).unlink()
    except OSError as error:
        return refused(
            f"the delete of {aside}, which holds the bytes of the open", error
        )
    return None


def back(checkout: Path, paths: tuple[str, str], why: str) -> str:
    """Link the moved item back to its path and remove the name aside; `why` it stays, and
    where it is when the way back fails."""
    path, aside = paths
    try:
        os.link(checkout / aside, checkout / path)
    except OSError as error:
        way = refused(f"its way back to {path}", error)
        return f"{why}; it is in {aside}, since {way}"
    try:
        (checkout / aside).unlink()
    except OSError as error:
        left = refused(f"the removal of {aside}", error)
        return f"{why}; a second name of it stays, since {left}"
    return why


def refused(what: str, error: OSError) -> str:
    """The reason for an act on the item that the file system refused."""
    reason = error.strerror or str(error)
    return f"the file system refused {what} ({reason})"
