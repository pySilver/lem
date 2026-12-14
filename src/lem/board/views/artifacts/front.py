"""The map of the tab Artifacts: the few files of a task a person reads, in this order, each only
when the task has it (`docs/plans/2026-12-13-artifacts-shows-one-map.md`, criterion 1):

- `task.md`, the request;
- `criteria.md`, else the task's plan while its worktree holds it (`listing.plan_of`);
- `report.md`;
- the proof pictures: each before and after picture of `media/` that a pair with an after holds
  (`model/task/media.py`, `shown_pairs`), the pictures the Overview shows and the retention of a
  landed task keeps, by their name with its numbers as numbers, the before first;
- the pull request text the record names (`landing.proposed.text`), which the retention of a
  landed task cuts;
- `merge-review.md`.

Every other file of the task is in the fold "All files" (`tab.py`). With no file named in its
address, the tab shows beside the map the first of the merge review, the report and the request
that the task has (`opening`); a phone opens on the map alone.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.views.artifacts.spots import CRITERIA_DOC, MEDIA_FOLDER
from lem.board.views.panel import review
from lem.model.task import media

if TYPE_CHECKING:
    from lem.board.views.artifacts.mapped import Entry
    from lem.board.views.world import Seen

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


def front_of(seen: Seen, entries: tuple[Entry, ...]) -> tuple[Entry, ...]:
    """The map's files of the task `seen`, of its files on the map `entries`, in the map's
    order, each with the words of its row."""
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


type Entries = tuple[Entry, ...]


def rest_of(entries: Entries, front: Entries) -> Entries:
    """The files of `entries` that the map `front` does not hold: those of the fold."""
    held = frozenset(entry.path for entry in front)
    return tuple(entry for entry in entries if entry.path not in held)


def opening(front: tuple[Entry, ...]) -> Entry | None:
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
