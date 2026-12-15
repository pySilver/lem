"""The bytes of the backlog item a task opens with, kept in the task's folder as
`item-at-open.md`, so that the cleanup of a task that landed can tell whether the owner changed
the item since the open.

Only an item of the backlog folder that git does not track in the main checkout gets a copy. A
tracked item leaves through the branch (`model/landing/propose_gates.own_item`), a reviewer's item
(`.lem/state/backlog/`) is no file of the owner's checkout, and an item whose path does not
resolve to itself inside the checkout (the backlog folder or the file itself a link) gets none,
so that no file outside the checkout is ever compared and removed. A task with no item gets none.

The open reads the bytes under the claim lock, and writes the copy after the record, only on the
call that made the record, by an exclusive create: a file in a task's folder before its record
reads as a task with no record (`store/task_file.published`), and a retry must never take the
owner's later edit for the bytes of the open. An open cut off between the two leaves no copy, and
its item stays. After the cleanup no step reads the copy, and it goes with the folder's young cut.
"""

from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from lem.app.tasks import ports
from lem.model.landing import polish
from lem.store import places, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git import GitPlaces
    from lem.records.record import Record

# The copy's name in the task's folder.
NAME = "item-at-open.md"


def itself(checkout: Path, path: str) -> bool:
    """Whether `path` resolves to itself inside `checkout`: no folder on its way and not the
    file itself is a link."""
    whole = checkout / path
    if whole.is_symlink():
        return False
    return whole.resolve() == checkout.resolve() / path


def candidate(checkout: Path, path: str | None) -> bool:
    """Whether `path` is an item of the backlog folder that resolves to itself; git's index is
    not read here."""
    if path is None or str(PurePosixPath(path).parent) != polish.BACKLOG:
        return False
    return itself(checkout, path)


def taken(git: GitPlaces, checkout: Path, path: str | None) -> bytes | None:
    """The bytes of the item `path` names, when it is a candidate that git does not track in
    `checkout`; None for every other item, and for one gone since the open checked it."""
    if path is None or not candidate(checkout, path):
        return None
    if git.tracked(checkout, path):
        return None
    try:
        return (checkout / path).read_bytes()
    except FileNotFoundError:
        return None


def read(found: places.Workspace, path: str | None) -> bytes | None:
    """`taken` with the git of the workspace, bound only for a candidate."""
    if not candidate(found.checkout, path):
        return None
    return taken(ports.bound(found).git, found.checkout, path)


def published(found: places.Workspace, record: Record) -> Record:
    """Publish the new `record` (`store/workspace.published`), with the bytes of its item read
    before it and kept in its folder after it; under the claim lock, on the call that makes
    the record."""
    body = read(found, record.task.backlog_item)
    written = workspace.published(found.state, record)
    kept(places.task_folder(found.state, record.task.slug), body)
    return written


def kept(folder: Path, body: bytes | None) -> None:
    """Write `body` as the copy in the task's `folder`, when there is one; a copy that is there
    already is never written over."""
    if body is None:
        return
    try:
        with (folder / NAME).open("xb") as copy:
            copy.write(body)
    except FileExistsError:
        return
