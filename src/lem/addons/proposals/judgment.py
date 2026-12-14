"""What `lem proposals verdict` gives: its day, the proposals it refuted, each pass with the path
its kept item will get, its harm, its why and the kept finding it came back after, the open
findings it closed as fixed, and the `worth: no` item of each refuted proposal."""

import datetime as dt

import msgspec

from lem.records.base import Frozen


class PassMade(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One pass: the proposal, its area, the path its item will get at the owner's Keep (no
    file is there yet), the judge's harm and line of why, and the kept finding it came back
    after, null for a pass that names none."""

    proposal: str
    area: str
    item_path: str = msgspec.field(name="item")
    harm: int
    why: str
    again: str | None = None


class Against(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The `worth: no` item of one refuted proposal: the proposal, and the item's path."""

    proposal: str
    path: str


class Judgment(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The verdicts written: the day, the names refuted, the passes, the names of the open
    findings closed as fixed, and the items decided against."""

    day: dt.date
    refuted: tuple[str, ...]
    passed: tuple[PassMade, ...]
    fixed: tuple[str, ...]
    decided_against: tuple[Against, ...]
