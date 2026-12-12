"""The owner's build of a plan he read, written in one write of its record: the task moves to
`building`, and its stop after the plan (`plan_only`, and `plan_only_word`, which says his "go
alone, plan only" set it) is cleared in the same write, so that a lead that reads step 3 of
`stages/plan.md` again after a new session does not stop at the plan a second time. The journal
keeps the stop (the move to `planned`) and his build; the build adds no key to the record
(`docs/plans/2026-12-05-fewer-lem-commands.md`, question 3 of the talk)."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.task import move_write
from lem.records.journal.task import StateNoted

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.record import Record

LINE = "the owner's build of the plan"


def by_owner(record: Record) -> bool:
    """Whether the task is `building` since the owner's build of its plan: its journal holds
    his build's move (`lem task build`) after its newest move to `planned`, so that a line of
    a hold put on and lifted since does not hide it."""
    if record.task.status != "building":
        return False
    moves = (
        entry for entry in reversed(record.journal) if isinstance(entry, StateNoted)
    )
    for entry in moves:
        if entry.line == LINE:
            return True
        if entry.status == "planned":
            return False
    return False


def built(record: Record, *, line: str, now: Moment) -> Record:
    """The record with the task in `building` since `now`, the move with `line` in its journal,
    and no stop after the plan; refused as `move_write.moved` refuses a move into a build."""
    moved = move_write.moved(record, status="building", line=line, now=now)
    task = replace(moved.task, plan_only=False, plan_only_word=False)
    return replace(moved, task=task)
