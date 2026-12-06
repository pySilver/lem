"""Jev's read of each item `file` is about to write with `worth: no`, before its one commit
(`docs/plans/2026-12-06-jev-worth-before-the-last-review.md`, task 1).

Jev reads the item in its `worth: no` form, as `propose` reads it at the tip
(`propose_jev.item_asked` of `items.read`), so that the read is kept under the key `propose`
looks for, and a run cut off before the commit finds it again. An item Jev reads at the bar of
`propose_jev.OVER_AT` or more is written `worth: later` in that same commit, and its place says
so: no commit comes after the review for it, and the review still covers the tip.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import items, propose_jev

if TYPE_CHECKING:
    from lem.model.landing.filing import Placed
    from lem.model.landing.filing_place import Write
    from lem.records.landing.review import JevRead

type Reads = dict[str, JevRead]


def asked_of(write: Write) -> propose_jev.Asked | None:
    """The item to write as Jev reads it, when it says `worth: no`; None otherwise."""
    found = items.read(write.path, write.text)
    if found is None or found.worth != "no":
        return None
    return propose_jev.item_asked(found)


def under(placed: Placed) -> tuple[propose_jev.Asked, ...]:
    """Each item to write with `worth: no`, as Jev reads it."""
    return tuple(filter(None, map(asked_of, placed.writes)))


def over(findings: tuple[propose_jev.Asked, ...], reads: Reads) -> frozenset[str]:
    """The path of each item whose read Jev scores at the bar or more."""
    return frozenset(
        one.label
        for one in findings
        if (score := reads[one.key].score) is not None and score >= propose_jev.OVER_AT
    )


def raised(placed: Placed, paths: frozenset[str]) -> Placed:
    """The places and the items to write, each item at `paths` with `worth: later`."""
    if not paths:
        return placed
    writes = tuple(
        write.later() if write.path in paths else write for write in placed.writes
    )
    filed = tuple(
        replace(one, worth="later")
        if one.disposition == "item" and one.path in paths
        else one
        for one in placed.filed
    )
    return replace(placed, writes=writes, filed=filed)
