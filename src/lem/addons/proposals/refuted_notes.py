"""`state/refuted-notes.json`: the owner's notes on a refuted proposal whose `worth: no` item is
gone, kept outside the backlog so that `lem proposals list` still gives them to the next retro.

A note on a refuted proposal goes into its item while the item is there (`note_writes.py`), as the
release before reads it. When the item is gone, the release before said "the item is gone" and
took the reply, so the note was lost; the next release writes no item for a refuted proposal at
all, and its notes land here. The store is a file of its own, beside `notes.json`, which the
release before rewrites whole and would empty of a key it does not know; no reader of the release
before globs the state folder's top, and retention prunes only its named folders. A note is kept
once by its proposal, its reply, its number there and its line, so a run cut off after this write
and before the reply is taken keeps one copy. Its struct is not strict: a key a later release adds
is read past (`lem.records.base`).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals.note_items import ItemNote, identity
from lem.kernel import files
from lem.kernel.errors import Fault
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

RECORD = "refuted-notes.json"


class Kept(Frozen, frozen=True, kw_only=True):
    """The owner's notes on refuted proposals with no item, in the order Lem took them."""

    notes: tuple[ItemNote, ...] = ()

    def of(self, proposal: str) -> tuple[ItemNote, ...]:
        """The notes on the proposal `proposal`, in their order."""
        return tuple(one for one in self.notes if one.proposal == proposal)


def named(note: ItemNote) -> tuple[str, str, int, int]:
    """What names a kept note once: its proposal, then its identity in an item."""
    return (note.proposal, *identity(note))


def read(state: Path) -> Kept:
    """The kept notes of the state folder `state`, none when it has no store."""
    path = state / RECORD
    try:
        return msgspec.json.decode(path.read_bytes(), type=Kept)
    except FileNotFoundError:
        return Kept()
    except msgspec.DecodeError as error:
        raise Fault(
            f"the record of the owner's notes on refuted proposals {path} does not read"
        ) from error


def write(state: Path, kept: Kept) -> None:
    """Write the store whole."""
    formatted = msgspec.json.format(msgspec.json.encode(kept), indent=2)
    files.write_whole(state / RECORD, b"".join((formatted, b"\n")))


def kept_aside(state: Path, note: ItemNote) -> tuple[bool, str]:
    """Keep `note` in the store of `state` unless it holds it already: whether it was written,
    and the line that says where. The caller holds the records' lock."""
    kept = read(state)
    if named(note) in set(map(named, kept.notes)):
        return False, f"{note.proposal}: the note is in {RECORD} already"
    write(state, Kept(notes=(*kept.notes, note)))
    which = f"note {note.number} of the reply {note.reply}"
    return True, f"{note.proposal}: {which} in {RECORD}, as its item is gone"
