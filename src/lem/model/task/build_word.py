"""The owner's build of a plan he read, written in one write of its record: the task moves to
`building`, and its stop after the plan (`plan_only`) is cleared in the same write, so that a lead
that reads step 3 of `stages/plan.md` again after a new session does not stop at the plan a second
time. The journal keeps the stop (the move to `planned`) and his build; the record's form does not
change (`docs/plans/2026-12-05-fewer-lem-commands.md`, question 3 of the talk)."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.task import holds

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.record import Record


def built(record: Record, *, line: str, now: Moment) -> Record:
    """The record with the task in `building` since `now`, the move with `line` in its journal,
    and no stop after the plan."""
    moved = holds.moved(record, status="building", line=line, now=now)
    return replace(moved, task=replace(moved.task, plan_only=False))
