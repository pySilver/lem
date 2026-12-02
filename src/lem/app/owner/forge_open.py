"""The open pull requests of a workspace, by the one rule that the board's status bar counts: a
task in `open` with a pull request on record. The board server's forge duty asks GitHub about
those and about each new round with a pull request on record (`watched`).

Of those, a missed look starves each one whose clock reached two look intervals: the clock starts
at the later of the last look that saw that pull request (`Seen.looked` of `forge.json`) and the
task's move to `open`. A `Seen` with no `looked`, as a `forge.json` of Lem 0.4.4 holds it, counts
from the file's `looked`, and a task the file has no `Seen` of counts from its move to `open`. The
board reads this from the task records and `forge.json` at each draw, with no part of it from the
server's duties, so it shows also while the duties do not run.
"""

from typing import TYPE_CHECKING

from lem.records.holds import Parked

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from datetime import datetime

    from lem.app.owner.forge import Look
    from lem.records.record import Record

# How often, at most, the server asks the forge about one workspace's open pull requests. A
# guess (2026-11-20): a merge on GitHub shows within a few minutes, and a call a few minutes
# stays far under the forge's limits.
LOOK_SECONDS = 180
# A pull request whose clock reaches two look intervals got no look it should have had: the
# plan's line (docs/plans/2026-11-30-board-looks-at-open-pull-requests.md, criterion 2).
MISSED_SECONDS = 2 * LOOK_SECONDS


def pull_of(record: Record) -> int | None:
    """The number of the task's open pull request: a task in `open` with a pull request."""
    pull = record.landing.pull if record.landing else None
    if record.task.status != "open" or pull is None:
        return None
    return pull.number


def numbered(records: Iterable[Record]) -> dict[str, int]:
    """Each open task with a pull request, and its number."""
    found: dict[str, int] = {}
    for record in records:
        number = pull_of(record)
        if number is not None:
            found[record.task.slug] = number
    return found


def watched(records: Iterable[Record]) -> dict[str, int]:
    """Each task whose pull request the server's forge duty looks at, and its number: an open
    one, and one in `landing` with a pull request on record, whose new round a merge on
    GitHub can end (the rule of who takes a due step gives that `merged` to the server); not
    one the owner parked (a blocked round can be parked), whose session books it after his
    resume."""
    found = numbered(records)
    for record in records:
        pull = record.landing.pull if record.landing else None
        if round_of(record) and pull is not None:
            found[record.task.slug] = pull.number
    return found


def round_of(record: Record) -> bool:
    """Whether the task runs a new round that the owner did not park."""
    task = record.task
    return task.status == "landing" and not isinstance(task.hold, Parked)


def looks_of(look: Look) -> dict[str, datetime]:
    """When the last look that saw each task's pull request ran, by the task's slug: its
    `Seen.looked`, or the file's `looked` for a `Seen` of Lem 0.4.4, which has none."""
    found: dict[str, datetime] = {}
    for slug, seen in look.seen.items():
        last = seen.looked or look.looked
        if last is not None:
            found[slug] = last
    return found


def starved(
    records: Iterable[Record], looks: Mapping[str, datetime], now: datetime
) -> dict[int, float]:
    """Each open pull request whose clock is two look intervals old or more at `now`, and the
    seconds since its clock started; `looks` is `looks_of` the look of `forge.json`."""
    found: dict[int, float] = {}
    for record in records:
        number = pull_of(record)
        if number is None:
            continue
        start = started(record.task.since, looks.get(record.task.slug))
        waited = (now - start).total_seconds()
        if waited >= MISSED_SECONDS:
            found[number] = waited
    return found


def started(moved: datetime, last: datetime | None) -> datetime:
    """When the clock of a missed look starts for one pull request: the later of the last look
    that saw it (`last`, none for a task that no look saw) and the task's move to `open`."""
    return moved if last is None else max(moved, last)
