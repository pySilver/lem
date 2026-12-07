"""The block of a landing whose explainer page no builder makes: a second give-up for the same tip
and round, or a skill that is not installed (`app/landing/explainer_round.py`).

The task goes back to `ready` with the `Blocked` hold, as after the stage's two repair builders
(`repair_limit.py`): the owner's go on, `lem task move SLUG ready --line "go on"`, clears it, and
the landing goes on with its round, where the page is due again. Until then the landing stops as
under any block: `start` refuses a task that a hold keeps, the board's guard and the session stop.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.records.holds import Blocked
from lem.records.journal.task import StateNoted

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.record import Record

READY = "ready"


def block_of(slug: str, tip: str, why: str, now: Moment) -> Blocked:
    """The block of the task `slug` whose page of `tip` no builder makes, and why."""
    command = f'lem task move {slug} {READY} --line "go on"'
    return Blocked(
        why=f"no builder made the explainer page of {tip}: {why}",
        fix=(
            "run lem doctor, which names the install line of a missing tool (the skill "
            "plannotator-visual-explainer, Google Chrome); then, on the owner's go on, "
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
    entry = StateNoted(at=now, status=READY, hold="blocked", line=hold.why)
    return replace(
        record,
        task=replace(task, status=READY, hold=hold, since=now),
        journal=(*record.journal, entry),
    )
