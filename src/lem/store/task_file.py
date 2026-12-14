"""Read a task file and name the files that a workspace scan reads. A record of the release
before is read in the form this release writes where the two differ (`night_form.py`), the
release stop of an older Lem is read gone (`old_stop.py`), and so is a hold that waits for a
release of Lem older than the one that runs (`release_wait.py`). A body that does not decode as a
record of this release is the fault `Unread` (`unread.py`), whose fix is the repair by the task's
own session.

A task folder that went away between the list of `tasks/` and the read of its record (the
prune's rename of an ended task out of `tasks/`, `store/retention/wipe.py`) is no task, as one
that was never listed (`present`); a folder that is there with no record that reads is damaged,
and refused, as before."""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel.errors import Fault, Refusal
from lem.records.record import Record
from lem.store import guard, night_form, old_stop, places, release_wait, unread

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

RECORD = "task.json"


def paths(state: Path) -> list[Path]:
    """The record path of each task folder that holds a task, published or damaged; refused
    when Lem cannot list the tasks folder, which is no empty workspace."""
    return list(filter(published, candidates(state)))


def candidates(state: Path) -> list[Path]:
    """The record path of each task folder, whether it holds a task or not (`published`
    says); refused when Lem cannot list the tasks folder, which is no empty workspace."""
    guard.readable(state)
    folder = state / "tasks"
    try:
        folders = sorted(folder.iterdir())
    except FileNotFoundError:
        return []
    except OSError as error:
        why = error.strerror or str(error)
        raise Refusal(
            "unread-task-record",
            f"Lem needs every task record for this step. It cannot list {folder}: {why}.",
            f"The owner restores read access to {folder} and tries again.",
        ) from error
    return [one / RECORD for one in folders if places.SLUG.fullmatch(one.name)]


def published(path: Path) -> bool:
    """Whether the folder of `path` holds a task: a file at the record path, or any file
    beside it but the lock and the temporary file its first write leaves (`tasks.create`).
    A folder Lem cannot look into holds one, so that its read names it."""
    try:
        path.lstat()
    except FileNotFoundError, NotADirectoryError:
        return left_files(path.parent)
    except OSError:
        return True
    return True


def left_files(folder: Path) -> bool:
    """Whether a task folder with no record still holds the files of a task."""
    try:
        names = [entry.name for entry in folder.iterdir()]
    except FileNotFoundError, NotADirectoryError:
        return False
    except OSError:
        return True
    return any(not before_first_record(name) for name in names)


def before_first_record(name: str) -> bool:
    """A file the first write of a record leaves when it is cut off: a lock, or the
    temporary file of `files.write_whole`."""
    return name.endswith(".lock") or name.startswith(f".{RECORD}.")


def read(path: Path, body: bytes | None = None) -> Record:
    """Read the record from its own folder, or the record `body` would be there; `Unread` when
    it does not decode as a record of this release."""
    if body is None:
        body = path.read_bytes()
    try:
        record = msgspec.json.decode(body, type=Record)
    except msgspec.DecodeError as error:
        raise unread.Unread(path, unread.began(body), str(error)) from error
    slug = path.parent.name
    named = record.task.slug
    if named != slug or not places.SLUG.fullmatch(slug):
        raise Fault(f"{path} is no task record for {slug}: it names {named}")
    return release_wait.read(old_stop.read(night_form.read(record)))


def required(path: Path) -> Record:
    """Refuse a decision that needs this record when the file does not read."""
    try:
        return read(path)
    except (Fault, OSError) as error:
        fix = f"The owner restores {path} and tries again."
        if isinstance(error, unread.Unread):
            fix = unread.REPAIR.format(slug=path.parent.name)
        raise Refusal(
            "unread-task-record",
            f"Lem cannot read the task record {path}, and this step needs it.",
            fix,
        ) from error


def present(path: Path) -> Record | None:
    """The record of `path`, or None when its folder holds no task now: it went away after the
    list that named it. Refused as `required` refuses when the folder is there and its record
    does not read."""
    try:
        return required(path)
    except Refusal:
        if published(path):
            raise
        return None


def every(state: Path) -> tuple[Record, ...]:
    """The record of each task folder of `state` that holds a task when it is read, or the
    refusal of the first one that does not read (`tasks.every`)."""
    return tuple(filter(None, map(present, paths(state))))


def named(state: Path, slugs: Iterable[str]) -> tuple[Record, ...]:
    """The records of the tasks `slugs` names that exist, for a decision about one task that
    reads only the tasks it names; refused when one of them does not read."""
    valid: list[str] = []
    for name in slugs:
        if places.SLUG.fullmatch(name) and name not in valid:
            valid.append(name)
    paths = (places.task_folder(state, slug) / RECORD for slug in valid)
    return tuple(filter(None, map(present, filter(published, paths))))
