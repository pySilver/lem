"""The old notes of the release before in a task's Inbox thread, as files of the task's folder:
the list Lem's board server keeps (`inbox/kept.json`, the server's alone) and the read marks of
the task's sessions (`inbox/read.json`, the sessions' alone) (`records/old_notes.py`;
`docs/plans/2026-12-04-questions-on-plannotator.md`, "A wait from the release before").

The server names each note it keeps after each look; `lem ask show` lists each with the owner's
replies (`old_listed.py`) and marks it read; the server withdraws a note once a session read it.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.kernel.errors import Fault
from lem.records.old_notes import OldNote, OldNotes, ReadNotes

if TYPE_CHECKING:
    from pathlib import Path

# The folder of the task's folder that holds the Inbox's files of the release before: each
# criteria copy in `inbox/QID/criteria.md`, and these two lists.
FOLDER = "inbox"
KEPT = "kept.json"
READ = "read.json"


def decoded[Listed](path: Path, kind: type[Listed]) -> Listed | None:
    """The list at `path`, or None when there is none."""
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return None
    try:
        return msgspec.json.decode(raw, type=kind)
    except msgspec.DecodeError as error:
        raise Fault(f"{path} does not read: {error}") from error


def kept_of(folder: Path) -> tuple[OldNote, ...]:
    """The old notes the server keeps for the task of `folder`."""
    found = decoded(folder / FOLDER / KEPT, OldNotes)
    return found.notes if found else ()


def keep(folder: Path, notes: tuple[OldNote, ...]) -> None:
    """Name `notes` as the old notes the server keeps for the task of `folder`, with no write
    when they are the ones named; with none, no list and no read marks are left."""
    if notes == kept_of(folder):
        return
    listed = folder / FOLDER / KEPT
    if not notes:
        listed.unlink(missing_ok=True)
        (folder / FOLDER / READ).unlink(missing_ok=True)
        return
    listed.parent.mkdir(parents=True, exist_ok=True)
    files.write_whole(listed, msgspec.json.encode(OldNotes(notes=notes)))


def read_of(folder: Path) -> frozenset[str]:
    """The messages of old notes a session of the task of `folder` read."""
    found = decoded(folder / FOLDER / READ, ReadNotes)
    return frozenset(found.read if found else ())


def marked(folder: Path, messages: tuple[str, ...]) -> None:
    """Mark the old notes of `messages` read by a session of the task of `folder`."""
    before = decoded(folder / FOLDER / READ, ReadNotes)
    done = before.read if before else ()
    read = tuple(dict.fromkeys((*done, *messages)))
    if read != done:
        body = msgspec.json.encode(ReadNotes(read=read))
        files.write_whole(folder / FOLDER / READ, body)
