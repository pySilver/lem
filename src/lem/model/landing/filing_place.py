"""The place of one defect a review saw outside the change, or of one should of the change it
called over the bar, by the review's call on it (`land.cmd_file` on `main`; rule 6 of the
builder's standing rules).

Over the bar it is an item with `worth: later`, cheap a line of the pull request. Under it, an
item is planned with `worth: no`, so that Jev's read of whether an open item holds it runs as for
any other write; it is written only when Jev then reads it over the bar, with `worth: later`, and
is otherwise a line with the review's reason (`filing_jev.raised`). One that an open item holds,
of the tip or of another open task's branch, gets no second file, but an over defect whose open
item says `worth: no` gets a new `worth: later` item that names the old one by its path, which
stays as it is. An item takes the first name that is free or holds this very defect already (a
second round saw it word for word, or a run cut off after its commit), and never the old one's.
"""

from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.model.landing import items
from lem.model.landing.elsewhere import Elsewhere, keys, shown
from lem.model.landing.holders import Holders
from lem.model.landing.item_names import NOW_OVER, Written, body, names_for
from lem.records.base import Frozen
from lem.records.landing.review import Filed

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.records.landing.review import Finding

type Worth = Literal["later", "no"]
LATER = "later"
REJECTED = "no"


class Shelf(Frozen, frozen=True, kw_only=True):
    """The backlog folder at the tip: the path of each file git has there, each item read,
    and the names taken on disk besides, a file git does not track among them; the items
    other open tasks' branches add; and the paths the own branch adds against its merge base.
    Only a file of the tip, or an item of another open branch, holds a defect; an item another
    task landed is held by its file of the tip (`Holders.now`); no name on disk is written
    over, and a name is chosen in the tip's folder alone."""

    folder: str
    paths: frozenset[str] = frozenset()
    shelved: tuple[items.BacklogItem, ...] = ()
    taken: frozenset[str] = frozenset()
    elsewhere: tuple[Elsewhere, ...] = ()
    own: frozenset[str] = frozenset()

    def held(self) -> frozenset[str]:
        """The key of each item that can hold a defect: each file of the tip by its path,
        and each item of another open branch as `SLUG:PATH`."""
        return self.paths | keys(self.elsewhere)

    def holders(self) -> Holders:
        """Where an open item can be: of the tip, of another open branch, and what the own
        branch adds."""
        elsewhere = keys(self.elsewhere)
        return Holders(elsewhere=elsewhere, tip=self.paths, own=self.own)

    def now(self, key: str | None) -> str | None:
        """The key the item of `key` is held by now (`Holders.now`)."""
        return self.holders().now(key)

    def holds(self, key: str | None) -> bool:
        """Whether an item holds `key` now, of the tip or of another open branch."""
        return self.holders().holds(key)

    def said_no(self, key: str | None) -> bool:
        """Whether the item that holds `key` now says `worth: no`."""
        found = self.now(key)
        return found is not None and items.worth_of(self.every(), found) == REJECTED

    def every(self) -> tuple[items.BacklogItem, ...]:
        """Each item that can hold a defect, under its key."""
        return (*self.shelved, *(one.keyed() for one in self.elsewhere))

    def occupied(self, old: str | None) -> frozenset[str]:
        """The names a new item does not take: each of the tip or on disk, and the path of
        the old item it goes beside, of the tip or of another open branch."""
        return self.paths | self.taken | set(filter(None, (old,)))


class Write(Frozen, frozen=True, kw_only=True):
    """An item to write: its path, its defect, what its text says besides, and the review
    round whose commit takes it."""

    path: str
    defect: items.Defect
    written: Written
    round: int

    @property
    def text(self) -> str:
        """The item's whole text, in the item format of rule 6."""
        return body(self.defect, self.written)

    def later(self) -> Write:
        """The same item with `worth: later`, which gives no `Decided against:` line."""
        return replace(self, written=replace(self.written, worth=LATER))


class Seen(Frozen, frozen=True, kw_only=True):
    """Where a defect was seen: the review's round, the task, the day of the review, and the
    day of the filing; `must` for a must-fix of the change that the owner chose to merge open
    at the stop after review rounds that keep leaving one (`app/landing/stop_merge.py`), which
    the base commit does not have."""

    round: int
    slug: str
    day: str
    today: str
    must: bool = False

    def line(self) -> str:
        """The item's line of where the defect was seen."""
        if self.must:
            return (
                f"A must-fix of the change of task {self.slug}, which review round "
                f"{self.round} found ({self.day}); the owner chose to merge the change with "
                "it open, filed as this item."
            )
        return (
            f"Seen outside the change by review round {self.round} of task {self.slug} "
            f"({self.day}); the base commit has it."
        )

    def line_of(self, finding: Finding) -> str:
        """The item's line of where its finding was seen: outside the change for a defect the
        base commit has, or in the change for a should over the bar, which the base never
        has."""
        if finding.level != "should":
            return self.line()
        return (
            f"Seen in the change by review round {self.round} of task {self.slug} "
            f"({self.day}), as a should over the bar."
        )


def defect_of(finding: Finding) -> items.Defect:
    """The defect of a finding, as an item is written for it."""
    return items.Defect(where=finding.where, title=finding.title, what=finding.what)


def seen_line(finding: Finding, held: str | None = None) -> str:
    """The line of a finding no item of this filing holds, for the pull request: its place,
    its title, the review's call with its why, and the open item that holds it, with the task
    whose branch adds it when it is another open task's."""
    line = f"`{finding.where}`: {finding.title}"
    if finding.why:
        line = f"{line}; {finding.against}: {finding.why}"
    if held:
        line = f"{line}; an open item holds it, {shown(held)}"
    return line


def cited(found: items.BacklogItem, old: str | None, *, must: bool) -> str | None:
    """Keep the citation of a must-fix item when its text names the rejected item."""
    if must and old is not None and NOW_OVER.format(old) in found.paragraphs:
        return old
    return None


def candidates(
    shelf: Shelf, defect: items.Defect, old: str | None
) -> Iterator[tuple[str, items.BacklogItem | None]]:
    """Each generated name that is free or holds this defect, past the old item's path."""
    indexed = {one.path: one for one in shelf.shelved}
    occupied = shelf.occupied(old)
    for path in map(f"{shelf.folder}/{{0}}".format, names_for(defect)):
        found = indexed.get(path)
        if path != old and items.holds(found, defect):
            yield path, found
        elif path not in occupied:
            yield path, None


def named(
    shelf: Shelf, defect: items.Defect, old: str | None, *, must: bool
) -> tuple[str, bool, str | None]:
    """The first eligible name, whether it holds the defect, and the item it cites.

    A must-fix needs a `worth: later` item. Skip matching rejected items and cite the
    first. An item named in `old` already takes its path, even on another task's branch.
    """
    paths = candidates(shelf, defect, old)
    while True:
        path, found = next(paths)
        if found is None:
            return path, False, old
        if not must or found.worth == LATER:
            return path, True, cited(found, old, must=must)
        if found.worth == REJECTED:
            old = old or path


def itemized(
    finding: Finding, shelf: Shelf, seen: Seen, old: str | None
) -> tuple[Filed, Write | None]:
    """The item of a defect over or under the bar, and its file to write unless one holds it;
    an item planned under the bar is written only when Jev raises it (`filing_jev.raised`)."""
    defect = defect_of(finding)
    path, held, cites = named(shelf, defect, old, must=seen.must)
    if held:
        return Filed(
            finding=finding.id,
            disposition="item",
            path=path,
            worth=items.worth_of(shelf.shelved, path),
            cites=cites,
        ), None
    worth: Worth = LATER if seen.must or finding.against == "over" else REJECTED
    return (
        Filed(
            finding=finding.id, disposition="item", path=path, worth=worth, cites=cites
        ),
        Write(
            path=path,
            defect=defect,
            written=Written(
                worth=worth,
                added=seen.today,
                seen=seen.line_of(finding),
                why=finding.why,
                cites=cites,
            ),
            round=seen.round,
        ),
    )
