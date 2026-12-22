"""Jev's read of each defect `file` planned an item with `worth: no` for, before anything is
written.

Jev reads the defect as the review wrote it (`filing_place.defect_of`: its place, its title and
its run), labeled by the planned path, and not the planned item's text, whose line of where it
was seen names the round: so each sighting of one defect, in any round, shares one read under
one key, and a run cut off before the commit finds it again. A defect Jev reads at the bar of
`propose_jev.OVER_AT` or more, whose run cites a real use or which another finding calls over
the bar, is written `worth: later` in that same commit, and its place says so: no commit comes after
the review for it, and the review still covers the tip. Any other planned write is dropped: the
defect is seen and not filed, and its place keeps its line and Jev's word for "Seen, not filed" of
the pull request. Only the citation's form is read here; the merge agent opens the record.
"""

import re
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

# The last line of a run that cites a real use: a record and the entry in it.
REAL_USE = re.compile(r"Real use: ([^\s#]+#[^\s#]+)")


def citation(run: str) -> str | None:
    """The real use a defect's run cites on its last line, `RECORD#ENTRY`; None for a run with
    no such line, or with one that lacks the record or the entry."""
    last = run.strip().rpartition("\n")[2]
    found = REAL_USE.fullmatch(last)
    return found[1] if found else None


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


def over(read: Jev | JevRead) -> bool:
    """Whether Jev scores the read, or the word a place keeps of it, at the bar or more."""
    return read.score is not None and read.score >= propose_jev.OVER_AT


def raises(
    finding: propose_jev.Asked, reads: Reads, called_over: frozenset[str]
) -> bool:
    """Whether a defect under the bar becomes an item: Jev reads it over the bar, and its run
    cites a real use or its planned path is one of `called_over`, which a finding that the
    review called over the bar shares."""
    shared = finding.label in called_over
    cited = citation(finding.defect.what) is not None
    return (shared or cited) and over(reads[finding.key])


def raised(
    placed: Placed, findings: tuple[propose_jev.Asked, ...], reads: Reads
) -> Placed:
    """The places and the items to write once Jev read each planned `worth: no` item: one
    that passes `raises` is written `worth: later`, and every other one is not written and its
    place is a seen line with Jev's word. Decided once for each path, so a second sighting of a
    defect in this run, which found the planned item by its path, goes with the first."""
    said = {one.label: reads[one.key] for one in findings}
    if not said:
        return placed
    up = frozenset(
        one.label for one in findings if raises(one, reads, placed.called_over)
    )
    kept = (written(write, said, up) for write in placed.writes)
    return replace(
        placed,
        writes=tuple(filter(None, kept)),
        filed=tuple(placed_as(one, said, up, placed.lines) for one in placed.filed),
    )


def written(write: Write, said: Reads, up: frozenset[str]) -> Write | None:
    """An item to write once Jev read the planned items: `worth: later` at a path of `up`,
    none at another path Jev read, else as it was."""
    if write.path not in said:
        return write
    return write.later() if write.path in up else None


def placed_as(
    one: Filed, said: Reads, up: frozenset[str], lines: dict[str, str]
) -> Filed:
    """The place of one finding once Jev read the planned items: an item at a path of `up`
    says `worth: later`, one at another path Jev read is the finding's seen line with Jev's
    word, and every other place stays."""
    read = said.get(one.path or "")
    if read is None or one.disposition != "item":
        return one
    if one.path in up:
        return replace(one, worth="later")
    word = Jev(score=read.score, not_asked=read.not_asked, at=read.at)
    return Filed(
        finding=one.finding, disposition="seen", line=lines[one.finding], jev=word
    )
