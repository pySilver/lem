"""Which defects `file` writes again, may judge, and asks Jev about (`land.cmd_file` on
`main`): the items it filed that the tip no longer holds, the defects `--same` and `--new` may
name, and those that get a file of their own with no word on them."""

from typing import TYPE_CHECKING

from lem.model.landing.elsewhere import filed_key

if TYPE_CHECKING:
    from lem.model.landing import filing_place
    from lem.model.landing.filing_plan import Place, Waiting
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Finding


def gone_of(landing: Landing, shelf: filing_place.Shelf) -> tuple[str, ...]:
    """The items `file` filed that the tip no longer holds."""
    paths = (filed.path for filed in landing.filed if filed.disposition == "item")
    return tuple(path for path in paths if path and path not in shelf.paths)


def again_of(
    landing: Landing, shelf: filing_place.Shelf, *, again: bool
) -> tuple[str, ...]:
    """The keys of the places given again: each open item a defect was the same as that the
    tip no longer holds, or that the branch of its task no longer adds and that task did not
    land (`land.to_file` on `main` reads the open item's presence each time), and with
    `--again` each item `file` filed that the tip no longer holds."""
    same = (filed_key(one) for one in landing.filed if one.disposition == "same")
    keyed = filter(None, same)
    left = tuple(key for key in keyed if not shelf.holds(key))
    if not again:
        return left
    return (*left, *gone_of(landing, shelf), *refuted_of(landing, shelf))


def refuted_of(landing: Landing, shelf: filing_place.Shelf) -> tuple[str, ...]:
    """The open items an over-bar defect was the same as that say `worth: no` now, at the tip
    or at the tip of the branch that adds them, an item another task landed by its file of the
    tip: `--again` gives such a defect an item of its own that names the old one (propose's
    `item-refuted`)."""
    over = {
        finding.id
        for review in landing.reviews
        for finding in review.findings
        if finding.against == "over"
    }
    same = (
        filed_key(one)
        for one in landing.filed
        if one.disposition == "same" and one.finding in over
    )
    return tuple(key for key in same if key and shelf.said_no(key))


def free_of(left: Waiting, shelf: filing_place.Shelf) -> set[str]:
    """The waiting defects that get an item, with no open item of the tip or of another
    open branch that holds them: those `--same` and `--new` may name."""
    found = (finding for _, finding in left)
    return {finding.id for finding in found if free(finding, shelf)}


def free(finding: Finding, shelf: filing_place.Shelf) -> bool:
    """Whether the defect gets an item, with no open item of the tip or of another open
    branch that holds it."""
    return finding.against != "cheap" and not shelf.holds(finding.open)


type Asked = tuple[Finding, ...]


def asks_of(left: Waiting, places: list[Place], named: set[str]) -> Asked:
    """The defects Jev is asked about before anything is written: each that gets a file of
    its own, beside no old item, that `--same` and `--new` do not name."""
    found = [finding for _, finding in left]
    # places_of supplies one place per finding. A length mismatch cannot reach here.
    pairs = zip(found, places, strict=True)  # pragma: no mutate
    return tuple(finding for finding, place in pairs if asked(finding, place, named))


def asked(finding: Finding, place: Place, named: set[str]) -> bool:
    """Whether Jev is asked about the defect: it gets a file of its own, beside no old item,
    and `--same` and `--new` do not name it."""
    filed, write = place
    return write is not None and filed.cites is None and finding.id not in named
