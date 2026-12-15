"""What `lem proposals list` gives: each proposal with its name, kind, day, fields and record,
its verdict and drop where it has them, a pass's review state, harm and why where
`review/findings.json` holds them (`review_findings.py`), the owner's notes on it where its item,
or for a refuted one with no item `refuted-notes.json`, keeps them, the newest run of each kind,
and what the import of his notes before the list did."""

import msgspec

from lem.addons.proposals.note_items import ItemNote
from lem.addons.proposals.noting import Imported
from lem.addons.proposals.record import Kind
from lem.addons.proposals.review_findings import State
from lem.records.base import Day, Frozen, Moment


class Listed(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One proposal: its name, kind and day, its fields, and its record."""

    name: str
    kind: Kind
    date: Day
    number: int
    area: str
    move: str
    body: str
    source: str
    where: str
    path: str = msgspec.field(name="file")


class RefutedOne(Listed, frozen=True, kw_only=True, omit_defaults=False):
    """A refuted proposal: the reviewer's reason and day, and the owner's notes on it that its
    item keeps, or `refuted-notes.json` when it has no item."""

    reason: str
    day: Day
    notes: tuple[ItemNote, ...] = ()


class PassedOne(Listed, frozen=True, kw_only=True, omit_defaults=False):
    """A passed proposal: its item's path, the day, whether the item is there, the owner's
    notes on it that the item keeps, and its review state, the judge's harm and why; the three
    are null for a pass an earlier release wrote, which `review/findings.json` does not hold.
    A pass of this release has no item until the owner's Keep, so `there` is false while it is
    `open`; after his Keep it is `kept`, and `there` is true until the item's file is gone: the
    cleanup after the merge of a task from it removes it unless the owner changed it
    (`app/landing/item_leaves.py`), the owner may delete it, or a branch removes it once git
    tracks it. Then the same change found again is a new finding (rule 1 of
    `prompts/proposals.md`)."""

    item_path: str = msgspec.field(name="item")
    day: Day
    there: bool
    notes: tuple[ItemNote, ...] = ()
    review: State | None = None
    harm: int | None = None
    why: str | None = None


class DroppedOne(Listed, frozen=True, kw_only=True, omit_defaults=False):
    """A proposal whose item the owner dropped: what the record says, the day, the item."""

    said: str
    day: Day
    item_path: str = msgspec.field(name="item")


class Newest(Frozen, frozen=True, kw_only=True):
    """The newest run of a kind: its day, moment and what it read."""

    date: Day
    at: Moment
    read: str


class Read(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """Every proposal by its verdict (a `RefutedOne`, `PassedOne` or `DroppedOne` in its
    list), the newest run of each kind (null with none), and what the import of the owner's
    notes before the list did (`notes_listed.first`)."""

    undecided: tuple[Listed, ...]
    refuted: tuple[Listed, ...]
    passed: tuple[Listed, ...]
    dropped: tuple[Listed, ...]
    newest: dict[Kind, Newest | None]
    notes_read: Imported = msgspec.field(default_factory=Imported)
