"""The write of a move that a task's own command makes, and the one place where every move into a
build meets the task's hold and the stop after review rounds that keep leaving a must-fix
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, criterion 1).

Three commands take a task into a build: `lem task move`, the owner's word that starts a queued
task (`lem task start`), and `lem task build`. Each writes its move through `moved`, which checks
the record its write reads under the task's lock, whatever its caller checked before, so that no
way into a build goes past the stop with no hold on the task (`table.unheld_stop`).
"""

from typing import TYPE_CHECKING

from lem.model.task import holds, table

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Status


def moved(record: Record, *, status: Status, line: str, now: Moment) -> Record:
    """The record with the move to `status` (`holds.moved`); refused with the task's hold
    (`table.held_refusal`) or the stop with no hold on the task (`table.unheld_stop`), the
    first that refuses it."""
    refused = table.held_refusal(record.task, status) or table.unheld_stop(
        record, status
    )
    if refused is not None:
        raise refused
    return holds.moved(record, status=status, line=line, now=now)
