"""A task's record, `tasks/SLUG/task.json`, read and written whole.

`update` holds the record lock over its read, the check of the revision the caller read, the
pure change, and the write, and over nothing else: an effect never runs under it. A stale
revision is refused, so that of two writers that read the same record the second learns of the
first instead of writing over it. `applied` holds the lock over the read, the change and the
write, for a writer whose change reads the record it is given: a write of another process since
that writer's last read is kept beside its own; `applied_if` writes nothing when its change finds
nothing to write. A change that gives an ended task another status is refused here too,
whichever command made it: an ended task stays ended, also for a command that never asked the
table of statuses (`model/task/table.py`).
"""

from collections.abc import Callable
from typing import TYPE_CHECKING

import msgspec

from lem.kernel import fence, files, locks, release
from lem.kernel.errors import Fault, Refusal
from lem.records.record import Record
from lem.store import count, forms, guard, places, task_file, unread

if TYPE_CHECKING:
    from pathlib import Path

RECORD = task_file.RECORD
LOCK = "task.lock"
# The statuses of an ended task, which the write keeps: the store may not import the table.
ENDED = frozenset(("landed", "answered", "dropped"))

type Change = Callable[[Record], Record]
# A change that gives None when it finds nothing to write (`applied_if`).
type Maybe = Callable[[Record], Record | None]


def encode(record: Record) -> bytes:
    """A record as its file holds it: JSON with two spaces of indent, and a line end. A record
    this release would not read back (an abbreviated commit, a time with no zone) is a fault,
    never a file."""
    formatted = msgspec.json.format(msgspec.json.encode(record), indent=2)
    try:
        msgspec.json.decode(formatted, type=Record)
    except msgspec.ValidationError as error:
        slug = record.task.slug
        raise Fault(f"the record of {slug} would not read back: {error}") from error
    return b"".join((formatted, b"\n"))


def writable(record: Record, running: str) -> None:
    """Refuse a write of a record of a form this release does not write, or of a newer release:
    the write would drop what this release does not know."""
    refusal = forms.refusal(record.task.slug, record.schema, record.release, running)
    if refusal is not None:
        raise refusal


def read(state: Path, slug: str) -> Record:
    """The record of `slug`; refused when the task does not exist, its folder lost its
    record, or its body does not read as a record of this release (`record-unread`); a fault
    when the file is no record of its folder."""
    guard.readable(state)
    path = places.task_folder(state, slug) / RECORD
    try:
        return task_file.read(path)
    except unread.Unread as error:
        raise unread.refusal(slug, error) from error
    except FileNotFoundError:
        if task_file.published(path):
            return task_file.required(path)
        raise Refusal(
            "no-task", f"no task {slug} here", "lem task list names the tasks"
        ) from None


def create(state: Path, record: Record) -> Record:
    """Write the first record of a new task, at revision 1 and of the form a key of it needs
    (`forms.marked`); refused when the task exists."""
    slug = record.task.slug
    folder = places.task_folder(state, slug)
    guard.writable(state)
    fence.inside_test_root(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / RECORD
    with locks.held(folder / LOCK):
        if path.exists():
            raise Refusal(
                "task-exists",
                f"a task {slug} is here already",
                "name the new task another way",
            )
        first = msgspec.structs.replace(forms.marked(record), revision=1)
        files.write_whole(path, encode(first))
    return first


def update(state: Path, slug: str, change: Change, expect: int) -> Record:
    """Apply `change` to the record at revision `expect`, and write it as the next revision;
    refused when another write came first, or when the record is of a newer form or release."""
    folder = places.task_folder(state, slug)
    guard.writable(state)
    with locks.held(folder / LOCK):
        record = read(state, slug)
        writable(record, release.running())
        if record.revision != expect:
            raise Refusal(
                "stale",
                f"{slug} is at revision {record.revision}, not {expect}: another write "
                "came first",
                "read the task again, and decide on what it says now",
            )
        return update_held(folder, record, change)


def applied(state: Path, slug: str, change: Change) -> Record:
    """Apply `change` to the record as it is now, read and written in one hold of the record
    lock, with the write guards of `update`: for a writer whose change reads the record it is
    given, so that a write of another process since its last read is kept beside its own and
    is no `stale` refusal (the checks' step, while the session marks its agents' spans)."""
    folder = places.task_folder(state, slug)
    guard.writable(state)
    with locks.held(folder / LOCK):
        record = read(state, slug)
        writable(record, release.running())
        return update_held(folder, record, change)


def applied_if(state: Path, slug: str, change: Maybe) -> tuple[Record, bool]:
    """As `applied`, for a change that may find nothing to write: the record after the change,
    and whether it was written; when `change` gives None, nothing is written and the record is
    the one read under the lock."""
    folder = places.task_folder(state, slug)
    guard.writable(state)
    with locks.held(folder / LOCK):
        record = read(state, slug)
        changed = change(record)
        if changed is None:
            return record, False
        writable(record, release.running())
        return update_held(folder, record, lambda _record: changed), True


def update_held(folder: Path, record: Record, change: Change) -> Record:
    """Write the next revision after the caller checked the record under its task lock, then
    the count's line of each decision the change added without the owner (`count.py`), which
    never fails the write; refused, with nothing written, when the change gives an ended task
    another status. The record keeps its form, or takes the higher one a key of it needs
    (`forms.marked`), so that the release before refuses to write it."""
    changed = forms.marked(change(record), record.schema)
    changed = msgspec.structs.replace(changed, revision=record.revision + 1)
    task, after = record.task, changed.task.status
    slug, status = task.slug, task.status
    if status in ENDED and after != status:
        raise Refusal(
            "ended",
            f"{slug} is {status}, and an ended task stays ended: the write that makes it "
            f"{after} is refused, and nothing is written",
            "new work for it is a new ask (/lem new), with a slug of its own",
        )
    files.write_whole(folder / RECORD, encode(changed))
    count.noted(folder.parents[1], record, changed)
    return changed


def every(state: Path) -> tuple[Record, ...]:
    """Every task record, or a refusal before a decision gets an incomplete set; a folder that
    went away between the list and the read is no task (`task_file.every`)."""
    return task_file.every(state)
