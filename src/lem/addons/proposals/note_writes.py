"""The owner's notes of his replies written into their items, under the records' lock
(`reviewer_items.held`), as a drop and a removal take it.

The line a note marks names its proposal by the nearest Lem heading at or above it
(`told_files.proposal_at`, the plan of 2026-12-05, decision 10), and the proposal finds its item
by the item's `proposals` front matter, never by its file name: an item of the backlog folder,
where the owner's Keep writes one, or a reviewer's item that is no copy of a kept item
(`noted_items.py`). A note on a refuted proposal with no item, as each one is now, is kept outside
the backlog (`refuted_notes.py`), so it is not lost when the reply is taken. A note on no
proposal, on an item that is gone (dropped, deleted, or a reviewer's item whose task landed), or on
an item a task that has not ended started from, is written nowhere and said with why. A note whose
identity the item holds already is not written again. Then each reply read is taken in
`notes.json` (`notes_store.py`).
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.addons.proposals import (
    days,
    names,
    note_items,
    noted_items,
    notes_store,
    refuted_notes,
    told_files,
)
from lem.kernel import files

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

    from lem.addons.proposals import heads
    from lem.addons.proposals.notes_open import Told
    from lem.model.asks.file_entries import FileNote

type Said = tuple[bool, str]


@dataclass(frozen=True, slots=True, kw_only=True)
class Replied:
    """One reply of the owner in a told thread: the told send, the reply's id, and his notes
    on the told file in it."""

    told: Told
    reply: str
    notes: tuple[FileNote, ...]


@dataclass(frozen=True, slots=True, kw_only=True)
class Shelf:
    """The items as the lock holds them, of the backlog folder and the reviewer's: each one's
    head, the task that started from each one held, by its path from the checkout, the day the
    notes are taken, and the state folder of the records."""

    heads: dict[Path, heads.Head]
    held: dict[str, str]
    today: dt.date
    state: Path

    def noted(self, one: Replied, note: FileNote) -> Said:
        """Write the note `note` of the reply `one` into its item: whether it was written, and
        the line that says where, or why not."""
        named = f"note {note.number} of the reply {one.reply}"
        proposal = proposal_of(one.told, note)
        if proposal is None:
            return False, f"{named} is on no proposal of its told file"
        made = note_items.item_note(
            proposal, (one.reply, one.told.name), note, self.today
        )
        path = self.item_of(proposal)
        if path is None:
            return self.gone(named, made)
        return self.into(path, named, made)

    def into(self, path: Path, named: str, made: note_items.ItemNote) -> Said:
        """Write the note `made`, called `named`, into the item at `path`, unless a task that
        has not ended started from that item."""
        where = noted_items.place_of(self.state, path)
        task = self.held.get(where)
        if task is not None:
            return (
                False,
                f"{named}: the task {task} started from the item of {made.proposal}",
            )
        return kept(path, made, where)

    def gone(self, named: str, made: note_items.ItemNote) -> Said:
        """The note `made` on a proposal with no item: kept outside the backlog when its
        record refutes it, else written nowhere."""
        if refuted(self.state, made.proposal):
            return refuted_notes.kept_aside(self.state, made)
        return (
            False,
            f"{named}: the item of {made.proposal} is gone (dropped, or landed)",
        )

    def item_of(self, proposal: str) -> Path | None:
        """The item that names `proposal`, None when it is gone."""
        found = (
            path for path, head in self.heads.items() if proposal in head.proposals
        )
        return next(found, None)


def proposal_of(told: Told, note: FileNote) -> str | None:
    """The proposal of the line the note marks in the told file; None for a note on no line,
    or on a line above the first proposal."""
    if note.first is None:
        return None
    return told_files.proposal_at(told.text, note.first)


def refuted(state: Path, proposal: str) -> bool:
    """Whether the day record of `proposal` in `state` refutes it; a refusal of a record that
    does not read goes up, so the reply is not taken and is read again."""
    found = names.parsed(proposal)
    if found is None:
        return False
    daily = days.path_of(state, found.kind, found.day)
    record = days.read(daily, found.kind)
    if record is None:
        return False
    return any(entry.number == found.number for entry in record.refuted)


def kept(path: Path, note: note_items.ItemNote, where: str) -> Said:
    """Write `note` into the item at `path`, `where` from the checkout, unless the item holds
    it already."""
    text = path.read_text(encoding="utf-8")
    held = set(map(note_items.identity, note_items.notes_in(text)))
    if note_items.identity(note) in held:
        return False, f"{note.proposal}: the note is in {where} already"
    files.write_whole(path, note_items.with_note(text, note).encode())
    return (
        True,
        f"{note.proposal}: note {note.number} of the reply {note.reply} in {where}",
    )


def shelf_of(state: Path, today: dt.date, *, noting: bool) -> Shelf:
    """The items of the backlog folder and the reviewer's of `state` with their heads and,
    when a note is to be written, the tasks that started from them."""
    claims = noted_items.holders(state) if noting else ()
    return Shelf(
        heads=noted_items.item_heads(state),
        held={path: task.slug for path, task in claims},
        today=today,
        state=state,
    )


def took(state: Path, found: list[Replied]) -> None:
    """Keep each reply of `found` as taken in `notes.json`."""
    taken = notes_store.read(state)
    for one in found:
        taken = notes_store.with_taken(taken, one.told.receipt.thread_id, (one.reply,))
    notes_store.write(state, taken)


def written(
    state: Path, found: list[Replied], today: dt.date
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Write each note of the replies `found` into its item and take the replies: the lines of
    the notes written, and of those not written with why. The caller holds the lock."""
    if not found:
        return (), ()
    shelf = shelf_of(state, today, noting=any(one.notes for one in found))
    said = [shelf.noted(one, note) for one in found for note in one.notes]
    took(state, found)
    done = tuple(line for wrote, line in said if wrote)
    return done, tuple(line for wrote, line in said if not wrote)
