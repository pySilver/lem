"""The map of the tab Artifacts: the few files of a task a person reads, each only when the task
has it: the request, the criteria or else the plan in the worktree, the report, the proof
pictures, the pull request text and the merge review. The pictures are the Overview's pairs
(`model/task/media.py`), the before first and the numbers in their names read as numbers. A file
that hangs on one of the map is on its row, and the rest fold under "All files".

With no file in its address, the tab opens the merge review, else the report, else the request.
A phone opens on the map alone.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.views.artifacts.spots import CRITERIA_DOC, MEDIA_FOLDER
from lem.board.views.panel import review
from lem.model.task import media

if TYPE_CHECKING:
    from lem.board.views.artifacts.mapped import Entry
    from lem.board.views.world import Seen

type Entries = tuple[Entry, ...]

TASK_DOC = "task.md"
REPORT_DOC = "report.md"
REQUEST = "The request"
CRITERIA = "The criteria"
PLAN = "The plan"
REPORT = "The report"
PULL = "The pull request text"
REVIEW = "The merge review"
# The files the tab shows beside the map when its address names none, the first the task has.
OPENS = (review.NAME, REPORT_DOC, TASK_DOC)


def front_of(seen: Seen, entries: Entries) -> Entries:
    """The map's files of the task `seen`, of its files on the tab `entries`
    (`listing.entries_of`), in the map's order, each with the words of its row."""
    by_path = {entry.path: entry for entry in entries}
    plan = next((entry for entry in entries if entry.first), None)
    criteria = by_path.get(CRITERIA_DOC)
    found = [
        titled(by_path.get(TASK_DOC), REQUEST),
        titled(criteria, CRITERIA) if criteria else titled(plan, PLAN),
        titled(by_path.get(REPORT_DOC), REPORT),
        *(pictured(by_path[path]) for path in proofs(by_path)),
        titled(pull_of(seen, by_path), PULL),
        titled(by_path.get(review.NAME), REVIEW),
    ]
    return tuple(entry for entry in found if entry is not None)


def opening(front: Entries) -> Entry | None:
    """The file the tab shows beside the map when its address names none: the merge review,
    else the report, else the request; None when the map holds none of them."""
    by_path = {entry.path: entry for entry in front}
    return next((by_path[name] for name in OPENS if name in by_path), None)


def titled(entry: Entry | None, title: str) -> Entry | None:
    """The file `entry` with the words of its row on the map, or None."""
    return None if entry is None else replace(entry, label=title)


def pictured(entry: Entry) -> Entry:
    """A proof picture with its file name as the words of its row."""
    return replace(entry, label=entry.path.removeprefix(MEDIA_FOLDER))


def proofs(paths: dict[str, Entry]) -> tuple[str, ...]:
    """The pictures of `paths` that a before and after pair with an after holds, the pairs by
    their name, each before its after."""
    pairs = media.shown_pairs(paths, media.BOARD)
    ordered = sorted(pairs, key=media.natural)
    return tuple(path for name in ordered for path in sides_of(pairs[name]))


def sides_of(sides: dict[str, str]) -> tuple[str, ...]:
    """The paths of a pair's pictures, its before first when it has one."""
    before = sides.get(media.BEFORE)
    after = sides[media.AFTER]
    return (after,) if before is None else (before, after)


def pull_of(seen: Seen, paths: dict[str, Entry]) -> Entry | None:
    """The file of the pull request text the task's record names, when the folder holds it."""
    landing = seen.record.landing
    proposed = landing.proposed if landing else None
    text = proposed.text if proposed else None
    return None if text is None else paths.get(text)
