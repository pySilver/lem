"""What was seen outside the change, in the proposal's details (`main:land.outside_parts`,
`item_lines`, `seen_line`): each item the branch adds to the backlog, or a review's finding was
filed as, under the heading its `worth` at the tip gives, an item another open task's branch
adds with that task, and a line for each defect a review saw that has no item and that no
builder fixed on the way, ending with Jev's word when `file` asked Jev about it (and why a high
score filed nothing), and a line for each finding whose item left that `lem land file --fixed`
or `--seen` recorded, a should of the change too, in the line it recorded; each line once: two
rounds that saw one defect word for word give it one line."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import propose_marks
from lem.app.landing.pr_words import Places, mended, outside
from lem.model.landing import filing_jev
from lem.model.landing.elsewhere import filed_key, shown
from lem.model.landing.propose_facts import Filing
from lem.model.landing.propose_lines import FILED, NOT_WORTH
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.app.landing.pr_inputs import Lines
    from lem.model.landing.propose_facts import Facts
    from lem.records.landing.review import Filed, Finding
    from lem.records.record import Record

type Headed = dict[str, list[str]]

# Why a defect that Jev reads over the bar has no item (`filing_jev.raises`).
UNCITED = "not filed: no record of real use cited"


def reviewed(
    landing: Landing, paths: set[str], elsewhere: frozenset[str]
) -> list[Filing]:
    """Each item a review's finding was filed as that is not among `paths` (an item of the
    base that holds the same defect), a must-fix the owner chose to merge with filed too, with
    the finding's title and the item's worth, and the
    task whose branch adds it while that branch still adds it, by its key in `elsewhere`: once
    that task landed the item, the record still names it, and the base holds the item."""
    titles = {
        one.id: one.title
        for review in landing.reviews
        for one in (*review.findings, *review.must)
    }
    found = []
    for filed in landing.filed:
        key = filed_key(filed)
        if filed.path and key and key not in paths:
            paths.add(key)
            title = titles.get(filed.finding)
            found.append(
                Filing(
                    path=filed.path,
                    title=title,
                    worth=filed.worth,
                    task=filed.task if key in elsewhere else None,
                )
            )
    return found


def filing_line(filing: Filing) -> str:
    """An item's line: `- `PATH`: TITLE`, with the task whose branch adds it when it is
    another open task's item."""
    said = f": {filing.title}" if filing.title else ""
    task = f" (the branch of task {filing.task} adds it)" if filing.task else ""
    return f"- `{filing.path}`{said}{task}"


def headed(landing: Landing, facts: Facts) -> Headed:
    """The line of each item under the heading its `worth` gives: the items the branch
    adds, then the review's that the branch does not."""
    added = list(facts.added)
    every = added + reviewed(landing, {one.path for one in added}, facts.elsewhere)
    by: Headed = {FILED: [], NOT_WORTH: []}
    for filing in every:
        worth = (filing.worth or "").strip().lower()
        by[NOT_WORTH if worth == "no" else FILED].append(filing_line(filing))
    return by


def seen_line(found: Finding) -> str:
    """A defect seen and not filed: its place, its title, the review's call with why, and
    the open item that holds it."""
    line = f"- `{found.where}`: {found.title}"
    if found.why:
        line = f"{line}; {found.against}: {found.why}"
    if found.open:
        line = f"{line}; an open item holds it, {shown(found.open)}"
    return line


def recorded(found: Finding, place: Filed | None) -> bool:
    """Whether the place is one that `lem land file --fixed` or `--seen` recorded, with its
    own line: seen, with a line and no word of Jev's, for a finding that is not cheap, whose
    place is seen only by those words (`model/landing/filing_marks.py`)."""
    if place is None or place.disposition != "seen" or place.jev is not None:
        return False
    return bool(place.line) and found.against != "cheap"


def worded(found: Finding, place: Filed | None) -> str:
    """A defect's seen line: the line `--fixed` or `--seen` recorded, "fixed in this change
    by COMMIT" or the owner's reason after `under:`; else its seen line, ending with Jev's
    word when `file` asked Jev about it. A seen place at the bar or more had no citation, and
    no open item held it when `file` asked: its line says the first and leaves out `open`."""
    if place is not None and recorded(found, place):
        return f"- {place.line}"
    if place is None or place.jev is None:
        return seen_line(found)
    word = propose_marks.ending(place.jev)
    if filing_jev.over(place.jev):
        return f"{seen_line(replace(found, open=None))}; {UNCITED}; {word}"
    return f"{seen_line(found)}; {word}"


def seen(landing: Landing, fixed: str) -> Lines:
    """Each defect a review saw outside the change that has no item and that a builder did
    not fix on the way, and each should of the change over the bar whose item left with its
    finding recorded as fixed in this change or set aside, each line once; any other should
    of the change over the bar is filed, never seen."""
    places = {found.finding: found for found in landing.filed}
    filed = {found.finding for found in landing.filed if found.path}
    left = (found for found in defects_of(landing, places) if found.id not in filed)
    kept = (found for found in left if not mended(fixed, places, found))
    lines = (worded(found, places.get(found.id)) for found in kept)
    return tuple(dict.fromkeys(lines))


def defects_of(landing: Landing, places: Places) -> Iterator[Finding]:
    """Each defect outside the change of each review that someone answered, and each should
    of the change over the bar whose place in `places` is seen."""
    seen_places = {
        finding for finding, place in places.items() if place.disposition == "seen"
    }
    for review in landing.reviews:
        if review.answered:
            yield from outside(review)
            shoulds = outside(review, should=True)
            yield from (found for found in shoulds if found.id in seen_places)


def parts(record: Record, facts: Facts, fixed: str) -> tuple[Headed, Lines]:
    """The step's item lines by heading, and its seen lines."""
    landing = record.landing or Landing()
    return headed(landing, facts), seen(landing, fixed)
