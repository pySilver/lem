"""The block of a landing whose explainer page or its picture could not be made: a second give-up
for the same tip and round since the last block, the builder's or Lem's for a picture it could not
take, or a skill that is not installed (`app/landing/explainer_end.py`).

The task goes back to `ready` with the `Blocked` hold, as after the stage's two repair builders
(`repair_limit.py`): the owner's go on, `lem task move SLUG ready --line "go on"`, clears it, and
the landing goes on with its round, where the page is due again: a give-up written before a block
is spent by it (`spent`), so the builder has its one more try after the go on. Until then the
landing stops as under any block: `start` refuses a task that a hold keeps, the board's guard and
the session stop.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.records.holds import Blocked
from lem.records.journal.task import StateNoted

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.landing.explainer import Page
    from lem.records.record import Record

READY = "ready"
BLOCKED = "blocked"


def spent(record: Record, page: Page) -> bool:
    """Whether a block of the task was noted at or after the give-up `page`, so that the
    owner's go on lifted it and the give-up counts no more."""
    return any(
        isinstance(entry, StateNoted) and entry.hold == BLOCKED and entry.at >= page.at
        for entry in record.journal
    )


def block_of(slug: str, tip: str, why: str, now: Moment) -> Blocked:
    """The block of the task `slug` whose page of `tip`, or its picture, could not be made, and
    why."""
    command = f'lem task move {slug} {READY} --line "go on"'
    return Blocked(
        why=f"the explainer page of {tip} or its picture could not be made: {why}",
        fix=(
            "run lem doctor, which names the install line of a missing tool (the skill "
            "plannotator-visual-explainer, a browser); then, on the owner's go on, "
            f"{command} clears the hold, and lem land next {slug} names the page again"
        ),
        since=now,
    )


def blocked(record: Record, *, tip: str, why: str, now: Moment) -> Record:
    """The record with the block of its page of `tip`, the task back to `ready`, and the block
    in its journal; a task that a hold keeps already stays as it is."""
    task = record.task
    if task.hold is not None:
        return record
    hold = block_of(task.slug, tip, why, now)
    entry = StateNoted(at=now, status=READY, hold=BLOCKED, line=hold.why)
    return replace(
        record,
        task=replace(task, status=READY, hold=hold, since=now),
        journal=(*record.journal, entry),
    )
