"""The place of each defect `file` gives (`land.cmd_file` on `main`): the round of its review,
where it was seen, and its place by the review's call and the open item that holds it, or the
owner's line when he set the same defect aside under an earlier round's number."""

from typing import TYPE_CHECKING

import msgspec

from lem.model.landing import filing_marks, filing_place, items
from lem.model.landing.elsewhere import parted
from lem.records.landing.record import Landing
from lem.records.landing.review import Filed

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.review import Finding, Reviewed
    from lem.records.record import Record

type Waiting = tuple[tuple[Reviewed, Finding], ...]
type Place = tuple[Filed, filing_place.Write | None]


def round_of(landing: Landing, review: Reviewed) -> int:
    """The round of the review: the answered reviews of the change up to it."""
    upto = landing.reviews[: landing.reviews.index(review) + 1]
    rounds = [one for one in upto if one.answered and one.of == "change"]
    return max(len(rounds), 1)


def seen_of(review: Reviewed, record: Record, world: World) -> filing_place.Seen:
    """Where the review's defects were seen, and the day they are filed."""
    return filing_place.Seen(
        round=round_of(record.landing or Landing(), review),
        slug=record.task.slug,
        day=review.at.date().isoformat(),
        today=world.now.date().isoformat(),
    )


def holder(
    finding: Finding, shelf: filing_place.Shelf, same: dict[str, str]
) -> str | None:
    """The key of the open item that holds a defect: the one `--same` names, else the
    review's `open`, of the tip or of another open task's branch, or by its file of the tip
    once that task landed it; None when no such item is on `shelf`."""
    key = shelf.now(same.get(finding.id) or finding.open)
    return key if key in shelf.held() else None


def place(
    finding: Finding,
    shelf: filing_place.Shelf,
    held_by: dict[str, str | None],
    seen: filing_place.Seen,
) -> Place:
    """One defect's place: a line for a cheap one; the open item that holds it (`holder`),
    with the task whose branch adds it; or an item, beside the open one when that says
    `worth: no` and the defect is over the bar, which names it by its path."""
    if finding.against == "cheap":
        line = filing_place.seen_line(finding)
        return Filed(finding=finding.id, disposition="seen", line=line), None
    held = held_by.get(finding.id)
    if held is None:
        return filing_place.itemized(finding, shelf, seen, None)
    task, path = parted(held)
    if finding.against == "over" and shelf.said_no(held):
        return filing_place.itemized(finding, shelf, seen, path)
    line = filing_place.seen_line(finding, held)
    return Filed(
        finding=finding.id, disposition="same", path=path, task=task, line=line
    ), None


def places_of(
    record: Record,
    world: World,
    left: Waiting,
    shelf: filing_place.Shelf,
    same: dict[str, str],
) -> list[Place]:
    """The place of each waiting defect; `same` names the item that holds a defect. Each
    holder is read before this run plans an item: a planned item may not be written, so it
    holds no defect that names its path."""
    found: list[Place] = []
    held_by = {finding.id: holder(finding, shelf, same) for _, finding in left}
    for seen in left:
        found.append(carried_or_placed(record, world, seen, shelf, held_by))
        shelf = shelved(shelf, found[-1][1])
    return found


def carried_or_placed(
    record: Record,
    world: World,
    seen: tuple[Reviewed, Finding],
    shelf: filing_place.Shelf,
    held_by: dict[str, str | None],
) -> Place:
    """The place of one waiting defect of the review that saw it: the owner's line when he set
    the same defect aside with `--seen` under the number of an earlier round
    (`filing_marks.carried`), else its place by the review's call."""
    review, finding = seen
    kept = filing_marks.carried(record.landing or Landing(), finding)
    if kept is None:
        return place(finding, shelf, held_by, seen_of(review, record, world))
    return kept, None


def shelved(
    shelf: filing_place.Shelf, write: filing_place.Write | None
) -> filing_place.Shelf:
    """The shelf with an item this run writes, so that the next defect's item takes another
    name, or finds it when it is the same defect."""
    if write is None:
        return shelf
    found = items.read(write.path, write.text)
    # The write came from itemized and always has a readable heading.
    more = (*shelf.shelved, found) if found else shelf.shelved  # pragma: no mutate
    paths = shelf.paths | {write.path}
    return msgspec.structs.replace(shelf, paths=paths, shelved=more)
