"""Jev's read of each defect `file` planned an item with `worth: no` for, before anything is
written (`docs/plans/2026-12-13-under-bar-defects-get-no-file.md`, task 1).

Jev reads the defect as the review wrote it (`filing_place.defect_of`: its place, its title and
its run), labeled by the planned path, and not the planned item's text, whose line of where it
was seen names the round: so each sighting of one defect, in any round, shares one read under
one key, and a run cut off before the commit finds it again. A defect Jev reads at the bar of
`propose_jev.OVER_AT` or more is written `worth: later` in that same commit, and its place says
so: no commit comes after the review for it, and the review still covers the tip. Every other
read, a lower score or no answer, drops the planned write: the defect is seen and not filed, and
its place keeps its line and Jev's word for the pull request's "Seen, not filed".
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import propose_jev
from lem.model.landing.filing_place import REJECTED
from lem.records.landing.review import Filed, Jev

if TYPE_CHECKING:
    from lem.model.landing.filing import Placed
    from lem.model.landing.filing_place import Write
    from lem.records.landing.review import JevRead

type Reads = dict[str, JevRead]


def asked_of(write: Write) -> propose_jev.Asked | None:
    """The defect of an item planned with `worth: no`, as Jev reads it, labeled by the
    planned path; None for an item of another worth."""
    if write.written.worth != REJECTED:
        return None
    return propose_jev.Asked(
        label=write.path, defect=write.defect, reason=bool(write.written.why)
    )


def under(placed: Placed) -> tuple[propose_jev.Asked, ...]:
    """The defect of each item planned with `worth: no`, as Jev reads it."""
    return tuple(filter(None, map(asked_of, placed.writes)))


def over(read: JevRead) -> bool:
    """Whether Jev scores the read at the bar or more."""
    return read.score is not None and read.score >= propose_jev.OVER_AT


def raised(
    placed: Placed, findings: tuple[propose_jev.Asked, ...], reads: Reads
) -> Placed:
    """The places and the items to write once Jev read each planned `worth: no` item: one
    read over the bar is written `worth: later`, and every other one is not written and its
    place is a seen line with Jev's word, also for a second sighting of its defect in this
    run, which found the planned item by its path."""
    said = {one.label: reads[one.key] for one in findings}
    if not said:
        return placed
    kept = (written(write, said) for write in placed.writes)
    return replace(
        placed,
        writes=tuple(filter(None, kept)),
        filed=tuple(placed_as(one, said, placed.lines) for one in placed.filed),
    )


def written(write: Write, said: Reads) -> Write | None:
    """An item to write once Jev read the planned items: raised to `worth: later` when Jev
    read it over the bar, none when Jev read it and did not raise it, else as it was."""
    read = said.get(write.path)
    if read is None:
        return write
    return write.later() if over(read) else None


def placed_as(one: Filed, said: Reads, lines: dict[str, str]) -> Filed:
    """The place of one finding once Jev read the planned items: an item at a path Jev read
    over the bar says `worth: later`, one at a path Jev did not raise is the finding's seen
    line with Jev's word, and every other place stays."""
    read = said.get(one.path or "")
    if read is None or one.disposition != "item":
        return one
    if over(read):
        return replace(one, worth="later")
    word = Jev(score=read.score, not_asked=read.not_asked, at=read.at)
    return Filed(
        finding=one.finding, disposition="seen", line=lines[one.finding], jev=word
    )
