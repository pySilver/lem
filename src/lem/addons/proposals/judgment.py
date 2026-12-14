"""What `lem proposals verdict` gives: its day, the proposals it refuted, and the item of each
area that passed. A refuted proposal gets no item; `decided_against` stays, always empty, so that
the release before still reads a judgment."""

import datetime as dt

import msgspec

from lem.records.base import Frozen


class ItemMade(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The item of one area that passed: its area, title, path and the proposals in it."""

    area: str
    title: str
    path: str
    proposals: tuple[str, ...]


class Against(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The `worth: no` item of one refuted proposal, as a release before wrote it: the
    proposal, and the item's path."""

    proposal: str
    path: str


class Judgment(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The verdicts written: the day, the names refuted, the items of the areas that passed,
    and the items decided against, none since a refuted proposal gets no item."""

    day: dt.date
    refuted: tuple[str, ...]
    items_made: tuple[ItemMade, ...] = msgspec.field(name="items")
    decided_against: tuple[Against, ...]
