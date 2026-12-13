"""Checks for a merge that is the owner's when origin's base moves: what `lem land next` names on
the checks' base and on the moved base. They name only what the app had before the kept read, so
that the cases that hold the criteria start on that commit too, and fail there on what it did."""

from typing import TYPE_CHECKING

from lem.model.landing import merge, mergeread, phases
from lem.model.landing.world import Rules
from unit.landing.merges import BY_MERGER, code_of
from unit.landing.worlds import TREE

if TYPE_CHECKING:
    from lem.model.landing.world import Due, World
    from lem.records.record import Record

LAND_OWNER = Rules(base="main", land="owner", commands=("true",))


def owners_merge(found: Due) -> bool:
    """Whether `found` is the owner's merge, which `lem land next` names."""
    return (found.step, found.by) == ("merge", "owner")


def stays_his(record: Record, before: World, after: World) -> None:
    """The owner's merge on the base `before`, and the same on the moved base `after`: no
    read covers `after`, `lem land next` names the same merge of his, for the same reason,
    and the merge agent may not merge there."""
    landing = record.landing
    assert landing is not None
    assert owners_merge(phases.due(record, before))
    assert mergeread.latest(landing, after.base_tree) is None
    assert phases.due(record, after) == phases.due(record, before)
    assert code_of(merge.decide(record, after, BY_MERGER, TREE)) in {
        "base",
        "merger-rule",
    }
