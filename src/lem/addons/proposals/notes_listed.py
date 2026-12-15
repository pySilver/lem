"""The owner's notes as `lem proposals list` gives them to the next retro: the import first, then
each proposal's notes from its item (the plan of 2026-12-05, task 6, and decision 13), and a
refuted proposal's notes from the store of those with no item (`refuted_notes.py`).

The import reads the told threads through the Inbox of the command's checkout only when a told
send has an undecided item, so a list with nothing told calls no program. An Inbox that does not
run, a thread that does not read, or a reply of a thread that does not read, is a line of the
list's `notes_read`, and the list goes on: the board server's look takes those notes when the
Inbox runs.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import (
    heads,
    item_files,
    note_items,
    notes_open,
    noting,
    refuted_notes,
)
from lem.addons.proposals.listed import PassedOne, RefutedOne
from lem.kernel.errors import Fault, Refusal
from lem.store import reviewer_items

if TYPE_CHECKING:
    import datetime as dt
    from collections.abc import Callable
    from pathlib import Path

    from lem.addons.proposals.listed import Listed
    from lem.addons.proposals.record import Passed, Refuted
    from lem.addons.proposals.review_findings import Finding
    from lem.ports.plannotator import Inbox

STOPPED = (
    "the owner's Inbox does not run, so the notes of {count} told file(s) wait for the board "
    "server's look when it runs"
)


@dataclass(frozen=True, slots=True, kw_only=True)
class RefutedItems:
    """Where the notes of the refuted proposals are: the `worth: no` item of each by the
    proposal's name, and the store of the notes on those with no item."""

    written: dict[str, list[Path]] = field(default_factory=dict)
    kept: refuted_notes.Kept = field(default_factory=refuted_notes.Kept)

    def notes_on(self, name: str) -> tuple[note_items.ItemNote, ...]:
        """The owner's notes on the refuted proposal `name`: its item's first, then the
        store's that the item does not hold."""
        found = self.written.get(name)
        written = notes_of(found[0], name) if found else ()
        held = set(map(refuted_notes.named, written))
        aside = (
            one for one in self.kept.of(name) if refuted_notes.named(one) not in held
        )
        return (*written, *aside)


def first(state: Path, bind: Callable[[], Inbox], today: dt.date) -> noting.Imported:
    """Take the owner's notes before the list, through the Inbox that `bind` gives; what did
    not go is a line of the result, never the list's refusal."""
    try:
        return taken(state, bind, today)
    except Refusal as refusal:
        return noting.Imported(problems=(refusal.why,))
    except Fault as fault:
        return noting.Imported(problems=(str(fault),))


def taken(state: Path, bind: Callable[[], Inbox], today: dt.date) -> noting.Imported:
    """The import through the Inbox that `bind` gives, bound only when a told send has an
    undecided item, and only when it runs."""
    opened = notes_open.opened(state)
    if not opened:
        return noting.Imported()
    inbox = bind()
    if not inbox.status().running:
        return noting.Imported(problems=(STOPPED.format(count=len(opened)),))
    return noting.imported(state, opened, inbox, today)


def refuted_items(state: Path) -> RefutedItems:
    """The `worth: no` item of each refuted proposal, by the proposal's name, and the store
    of the notes on those with no item."""
    folder = state / reviewer_items.BACKLOG
    return RefutedItems(
        written=heads.refuted_items(item_files.backlog_heads(folder)),
        kept=refuted_notes.read(state),
    )


def notes_of(path: Path, name: str) -> tuple[note_items.ItemNote, ...]:
    """The owner's notes on the proposal `name` that the item at `path` keeps; none when the
    item is gone."""
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError, IsADirectoryError:
        return ()
    return tuple(one for one in note_items.notes_in(text) if one.proposal == name)


def refuted_one(
    one: Listed, refuted: Refuted, refuted_items: RefutedItems
) -> RefutedOne:
    """A refuted proposal, with the owner's notes on it that its `worth: no` item keeps, or
    the store when it has no item."""
    return RefutedOne(
        **msgspec.structs.asdict(one),
        reason=refuted.reason,
        day=refuted.day,
        notes=refuted_items.notes_on(one.name),
    )


def passed_one(
    state: Path, one: Listed, passed: Passed, finding: Finding | None
) -> PassedOne:
    """A passed proposal is still in the backlog when the current file names it, with the
    owner's notes on it that the file keeps, and its review state, harm and why from its
    finding, none for a pass with no finding."""
    path = item_path_of(passed, finding)
    kept = item_files.item_file(state, path)
    there = one.name in heads.read(kept).proposals
    return PassedOne(
        **msgspec.structs.asdict(one),
        item_path=path,
        day=passed.day,
        there=there,
        notes=notes_of(kept, one.name) if there else (),
        review=None if finding is None else finding.state,
        harm=None if finding is None else finding.harm,
        why=None if finding is None else finding.why,
    )


def item_path_of(passed: Passed, finding: Finding | None) -> str:
    """The path of a pass's item: the one an earlier release filed it at, for a pass with no
    finding; else the one the owner's Keep wrote, as its finding holds it, or the one his Keep
    will write, in the backlog folder."""
    if finding is None:
        return passed.item_path
    return finding.item_path or item_files.kept_path(passed.item_path)
