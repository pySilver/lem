"""The owner's notes as `lem proposals list` gives them to the next retro: the import first, then
each proposal's notes from its item (the plan of 2026-12-05, task 6, and decision 13).

The import reads the told threads through the Inbox of the command's checkout only when a told
send has an undecided item, so a list with nothing told calls no program. An Inbox that does not
run, a thread that does not read, or a reply of a thread that does not read, is a line of the
list's `notes_read`, and the list goes on: the board server's look takes those notes when the
Inbox runs.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import heads, item_files, note_items, notes_open, noting
from lem.addons.proposals.listed import PassedOne, RefutedOne
from lem.kernel.errors import Fault, Refusal
from lem.store import reviewer_items

if TYPE_CHECKING:
    import datetime as dt
    from collections.abc import Callable
    from pathlib import Path

    from lem.addons.proposals.listed import Listed
    from lem.addons.proposals.record import Passed, Refuted
    from lem.ports.plannotator import Inbox

type RefutedItems = dict[str, list[Path]]

STOPPED = (
    "the owner's Inbox does not run, so the notes of {count} told file(s) wait for the board "
    "server's look when it runs"
)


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
    """The `worth: no` item of each refuted proposal, by the proposal's name."""
    folder = state / reviewer_items.BACKLOG
    return heads.refuted_items(item_files.backlog_heads(folder))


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
    """A refuted proposal, with the owner's notes on it that its `worth: no` item keeps."""
    kept = refuted_items.get(one.name)
    return RefutedOne(
        **msgspec.structs.asdict(one),
        reason=refuted.reason,
        day=refuted.day,
        notes=notes_of(kept[0], one.name) if kept else (),
    )


def passed_one(state: Path, one: Listed, passed: Passed) -> PassedOne:
    """A passed proposal is still in the backlog when the current file names it, with the
    owner's notes on it that the file keeps."""
    kept = item_files.file_of(state, passed.item_path)
    there = one.name in heads.read(kept).proposals
    return PassedOne(
        **msgspec.structs.asdict(one),
        item_path=passed.item_path,
        day=passed.day,
        there=there,
        notes=notes_of(kept, one.name) if there else (),
    )
