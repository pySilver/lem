"""The due step over drawn records and worlds (`model/landing/phases.py`, `landing.md` B, C and
H 6): it is total and the same on each call, it names a step or a rest of the known set, a merge
names who merges, what the record alone decides is the same in every world, the rows of
`preparing` are taken in their order, an ended task goes only to its cleanup, and a step cut off
after its effect and before its record is due again or a later one is, never an earlier one."""

from typing import TYPE_CHECKING

from hypothesis import given

from lem.model.landing import invariants, phases
from lem.model.landing.world import Due, Held
from lem.records.landing.record import Landing
from model.landings import (
    ENDED,
    LANDING,
    near_records,
    near_worlds,
    records,
    worlds,
)

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record


@LANDING
@given(records(ENDED), worlds())
def test_an_ended_task_goes_only_to_the_merge_bookkeeping_and_its_cleanup(
    record: Record, world: World
) -> None:
    found = phases.due(record, world)
    assert found.step in {*invariants.AFTER_END, "done"}
    if found.step != "done":
        assert (
            invariants.ended(record.task.slug, record.task.status, found.step) is None
        )
    if record.task.status != "landed":
        assert found.step != "merged"


@LANDING
@given(
    near_records(("landing", "landing", "landing", "ready"))
    | records(("ready", "landing")),
    near_worlds() | worlds(),
)
def test_in_preparing_every_row_before_the_due_one_holds(
    record: Record, world: World
) -> None:
    found = phases.due(record, world)
    rows = [rule(record, world) for rule in phases.PREPARING]
    landing = record.landing or Landing()
    pull = world.pull
    if landing.pull is not None and pull is not None and pull.state == "merged":
        assert found.step == "merged"
        return
    due = [row for row in rows if isinstance(row, Due)]
    if not due:
        assert found.step == "wait"
        return
    before = rows[: rows.index(due[0])]
    assert found == due[0]
    assert all(isinstance(row, Held) for row in before)
