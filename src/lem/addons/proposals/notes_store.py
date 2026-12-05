"""`state/notes.json`: the owner's replies in each told thread whose notes Lem has taken, by the
thread's id, so that a look reads a reply once (the plan of 2026-12-05, task 6).

It only spares the reads: the note's identity in the item (`note_items.py`) keeps a note from
being written twice, so a stop between the item's write and this file's write gives no second
note. A new file, which no release before reads (the two-release rule of AGENTS.md); a key a
later release adds is read past (`lem.records.base`).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.kernel.errors import Fault
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

RECORD = "notes.json"


class Taken(Frozen, frozen=True, kw_only=True):
    """The ids of the owner's replies taken, by the id of the told thread they came in."""

    threads: dict[str, tuple[str, ...]] = msgspec.field(default_factory=dict)

    def of(self, thread: str) -> frozenset[str]:
        """The replies of the thread `thread` taken already."""
        return frozenset(self.threads.get(thread, ()))


def read(state: Path) -> Taken:
    """The replies taken in the state folder `state`, none when it has no record."""
    path = state / RECORD
    try:
        return msgspec.json.decode(path.read_bytes(), type=Taken)
    except FileNotFoundError:
        return Taken()
    except msgspec.DecodeError as error:
        raise Fault(f"the record of the owner's notes {path} does not read") from error


def with_taken(taken: Taken, thread: str, replies: tuple[str, ...]) -> Taken:
    """The record with the replies `replies` of the thread `thread` taken too."""
    kept = taken.threads.get(thread, ())
    added = tuple(reply for reply in replies if reply not in kept)
    return Taken(threads={**taken.threads, thread: (*kept, *added)})


def write(state: Path, taken: Taken) -> None:
    """Write the record whole."""
    formatted = msgspec.json.format(msgspec.json.encode(taken), indent=2)
    files.write_whole(state / RECORD, b"".join((formatted, b"\n")))
