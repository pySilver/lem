"""A task's record, `tasks/SLUG/task.json`, read and written whole (the design's part 3, "A
write").

`update` holds the record lock over its read, the check of the revision the caller read, the
pure change, and the write, and over nothing else: an effect never runs under it. A stale
revision is refused, so that of two writers that read the same record the second learns of the
first instead of writing over it. A change that gives an ended task another status is refused
here too, whichever command made it: an ended task stays ended, also for a command that never
asked the table of statuses (`model/task/table.py`).
"""

from collections.abc import Callable
from typing import TYPE_CHECKING

import msgspec

from lem.kernel import fence, files, locks, release
from lem.kernel.errors import Fault, Refusal
from lem.records.record import SCHEMA, Record
from lem.store import count, guard, places, task_file

if TYPE_CHECKING:
    from pathlib import Path

RECORD = task_file.RECORD
LOCK = "task.lock"
# The statuses of an ended task, which the write keeps: the store may not import the table.
ENDED = frozenset(("landed", "answered", "dropped"))

type Change = Callable[[Record], Record]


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
    """Refuse a write of a record that a newer form or a newer release wrote: the write would
    drop what this release does not know."""
    slug = record.task.slug
    if record.schema != SCHEMA:
        raise Refusal(
            "record-form",
            f"the record of {slug} is of form {record.schema}, and this Lem writes form "
            f"{SCHEMA}",
            "the owner updates Lem, then runs the command again",
        )
    if release.newer(record.release, running):
        raise Refusal(
            "newer-release",
            f"{slug} began on Lem {record.release}, which is newer than this Lem, {running}",
            "the owner updates Lem, then runs the command again",
        )


def read(state: Path, slug: str) -> Record:
    """The record of `slug`; refused when the task does not exist or its folder lost its
    record, a fault when the file is no record."""
    guard.readable(state)
    path = places.task_folder(state, slug) / RECORD
    try:
        return task_file.read(path)
    except FileNotFoundError:
        if task_file.published(path):
            return task_file.required(path)
        raise Refusal(
            "no-task", f"no task {slug} here", "lem task list names the tasks"
        ) from None


def create(state: Path, record: Record) -> Record:
    """Write the first record of a new task, at revision 1; refused when the task exists."""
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
        first = msgspec.structs.replace(record, revision=1)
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


def update_held(folder: Path, record: Record, change: Change) -> Record:
    """Write the next revision after the caller checked the record under its task lock, then
    the count's line of each decision the change added without the owner (`count.py`), which
    never fails the write; refused, with nothing written, when the change gives an ended task
    another status."""
    changed = msgspec.structs.replace(change(record), revision=record.revision + 1)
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
    """Every task record, or a refusal before a decision gets an incomplete set."""
    return tuple(map(task_file.required, task_file.paths(state)))
