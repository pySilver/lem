"""The told sends whose thread the look at the owner's notes reads: each receipt of `told/`
(`told_record.py`) one of whose proposals has an undecided item, of any age (the plan of
2026-12-05, decision 13). An undecided item is a `worth: later` item that names the proposal, in
the backlog folder, where the owner's Keep writes it, or in the reviewer's folder, but no copy of a
kept item there (`noted_items.py`): the owner has not dropped it, and it is still there (a
reviewer's item goes when its task lands; a kept item goes when its task lands, unless he changed
it, or when he deletes it). So the reads are bounded by the open items, and no list of threads,
with its limit, hides one.

A receipt whose thread is the review thread (`review_sent.THREAD`) is left out: his notes there
come with his picks, which `review_picks.py` reads, and a kept item names its proposal, so the
look would read the review thread once for each such receipt and take his picks as notes (the
plan of the whole, `docs/plans/2026-12-13-periodic-review-one-message.md`, decision 12).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import names, noted_items, review_sent, told_files
from lem.addons.proposals.told_record import ToldRecord
from lem.kernel.errors import Fault
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path


class Told(Frozen, frozen=True, kw_only=True):
    """One told send: its receipt, the name of its file, and the file's text, which every line
    of the owner's notes points into."""

    receipt: ToldRecord
    name: str
    text: str


def receipts_of(state: Path) -> list[tuple[Path, ToldRecord]]:
    """Each receipt of the told folder of `state`, by its path, in the order of their names."""
    folder = state / told_files.FOLDER
    paths = sorted(folder.glob("*.json")) if folder.is_dir() else []
    return [(path, receipt_of(path)) for path in paths]


def receipt_of(path: Path) -> ToldRecord:
    """The receipt at `path`; a fault when it does not read."""
    try:
        return msgspec.json.decode(path.read_bytes(), type=ToldRecord)
    except msgspec.DecodeError as error:
        raise Fault(f"the receipt of a told send {path} does not read") from error


def undecided(state: Path) -> frozenset[str]:
    """The proposals that a `worth: later` item of the backlog folder, or of the reviewer's
    folder, names."""
    found = noted_items.item_heads(state)
    later = (head.proposals for head in found.values() if head.worth == "later")
    return frozenset(name for named in later for name in named)


def proposals_of(receipt: ToldRecord) -> frozenset[str]:
    """The names of the proposals the told send of `receipt` holds."""
    return frozenset(
        names.name_of(receipt.kind, receipt.date, number)
        for number in receipt.proposals
    )


def told_of(path: Path, receipt: ToldRecord) -> Told:
    """The told send of the receipt `receipt` at `path`, with its file's text."""
    told = path.with_suffix(".md")
    text = told.read_text(encoding="utf-8")
    return Told(receipt=receipt, name=told.name, text=text)


def opened(state: Path) -> tuple[Told, ...]:
    """Each told send of the state folder `state` with an undecided item, in the order of
    their names, but one that the review thread carried; none when the folder has no told
    send."""
    receipts = [
        (path, receipt)
        for path, receipt in receipts_of(state)
        if receipt.thread != review_sent.THREAD
    ]
    if not receipts:
        return ()
    waiting = undecided(state)
    return tuple(
        told_of(path, receipt)
        for path, receipt in receipts
        if proposals_of(receipt) & waiting
    )
