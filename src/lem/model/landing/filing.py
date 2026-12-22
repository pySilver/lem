"""`file`: every defect a review saw outside the change, and every should of the change it
called over the bar, gets its place (`land.cmd_file` on `main`).

It holds while each such finding of the reviews that answered has its place; a should of the
change is filed by the same steps, `worth: later`. `decide` gives each
waiting defect its place (`model/landing/filing_place.py`) and the items to write, one commit
for each review round; a planned `worth: no` item is written `worth: later` only when it passes
`filing_jev.raises`, and is otherwise a line under "Seen, not filed"; `--same` and `--new` judge an
item Jev named, and `--again` gives a finding whose item the tip no longer holds its place once
more, by the same rule.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel.errors import Refusal
from lem.model.landing import (
    carry,
    filing_asks,
    filing_flags,
    filing_place,
    filing_plan,
)
from lem.model.landing.elsewhere import filed_key
from lem.model.landing.world import Due, Held, World
from lem.records.base import Frozen
from lem.records.landing.record import Landing
from lem.records.landing.review import Filed, Finding

if TYPE_CHECKING:
    from lem.records.record import Record

STEP = "file"


class Placed(Frozen, frozen=True, kw_only=True):
    """Each waiting defect's place, the items to write, the defects Jev is asked about first
    (a file of their own, no word of the owner's agent on them), each one's line under "Seen,
    not filed" by its finding, which a planned `worth: no` item becomes when nothing raises it
    (`filing_jev.raised`), and the path of each item of this branch that a defect called over
    the bar is filed as; an open item that holds one may be another task's."""

    filed: tuple[Filed, ...] = ()
    writes: tuple[filing_place.Write, ...] = ()
    asks: tuple[Finding, ...] = ()
    lines: dict[str, str] = msgspec.field(default_factory=dict)
    called_over: frozenset[str] = frozenset()

    @classmethod
    def made(
        cls, left: filing_plan.Waiting, places: list[filing_plan.Place], named: set[str]
    ) -> Placed:
        """The places of the waiting defects `left`; `named` are those `--same` and `--new`
        judged."""
        pairs = zip(left, places, strict=True)
        return cls(
            filed=tuple(filed for filed, _ in places),
            writes=tuple(write for _, write in places if write is not None),
            asks=filing_asks.asks_of(left, places, named),
            lines={finding.id: filing_place.seen_line(finding) for _, finding in left},
            called_over=frozenset(
                filed.path
                for (_, finding), (filed, _) in pairs
                if finding.against == "over"
                and filed.disposition == "item"
                and filed.path
            ),
        )


def waiting(landing: Landing, again: tuple[str, ...] = ()) -> filing_plan.Waiting:
    """Findings without a place, and those whose item `again` names, to place once more. Only
    the newest answered change review can send a new should from the change to the backlog."""
    newest = carry.newest(landing)
    superseded = {
        finding.id
        for review in landing.reviews
        if review.of == "change" and review is not newest
        for finding in review.findings
        if finding.level == "should"
    }
    renewed = {filed.finding for filed in landing.filed if filed_key(filed) in again}
    done = superseded.union(filed.finding for filed in landing.filed) - renewed
    return tuple(
        (review, finding)
        for review in landing.reviews
        if review.answered
        for finding in review.findings
        if finding.id in review.to_file and finding.id not in done
    )


def holds(record: Record, world: World) -> Held | Due:
    """Whether every defect outside the change and every should over the bar of the
    reviews that answered has its place."""
    left = waiting(record.landing or Landing())
    if left:
        return Due(
            step=STEP,
            why=f"{len(left)} findings to file wait for their place: defects outside the "
            "change, or shoulds of the change over the bar",
        )
    return Held(
        why="every defect outside the change and every should over the bar has its place"
    )


def refused(
    landing: Landing, shelf: filing_place.Shelf, flags: filing_flags.Flags, slug: str
) -> Refusal | dict[str, str]:
    """The defects `--same` names with their items, or why the words may not be taken."""
    same = filing_flags.same_of(flags, shelf.folder, shelf.held())
    if isinstance(same, Refusal):
        return same
    gone = filing_asks.gone_of(landing, shelf)
    again = filing_asks.again_of(landing, shelf, again=flags.again)
    free = filing_asks.free_of(waiting(landing, again), shelf)
    found = (
        filing_flags.both_refused(same, flags)
        or filing_flags.stray_refused({*same, *flags.new}, free)
        or filing_flags.gone_refused(gone, slug, again=flags.again)
    )
    return found or same


def decide(
    record: Record, world: World, shelf: filing_place.Shelf, flags: filing_flags.Flags
) -> Refusal | Placed:
    """Each waiting defect's place, or why none may be given now."""
    landing, slug = record.landing or Landing(), record.task.slug
    same = refused(landing, shelf, flags, slug)
    if isinstance(same, Refusal):
        return same
    left = waiting(landing, filing_asks.again_of(landing, shelf, again=flags.again))
    places = filing_plan.places_of(record, world, left, shelf, same)
    return Placed.made(left, places, {*same, *flags.new})
