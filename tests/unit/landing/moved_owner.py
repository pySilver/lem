"""Reads and checks for a merge that is the owner's when origin's base moves: the merge agent's
reads of one tip on the checks' base T1 and on the moved bases T2 and T3, and what the owner
sees on each. They name only what the app had before the kept read, so that the cases that
hold the criteria start on that commit too, and fail there on what it did."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.addons.inbox import merges as inbox_merges
from lem.addons.inbox import source
from lem.board.duties import merge_wakes
from lem.model.landing import merge, mergeread, phases
from lem.model.landing.world import Rules
from lem.model.owner import due as owner_due
from lem.model.owner import merging, waiting
from lem.model.owner.looks import Look, MergeBasis
from unit.landing.merges import BY_MERGER, MOVED, MOVED_TREE, code_of
from unit.landing.worlds import BASE, MOMENT, READ, TREE

if TYPE_CHECKING:
    from lem.addons.inbox.records import Wait
    from lem.model.landing.world import Due, World
    from lem.records.landing.propose import MergeRead
    from lem.records.record import Record

NOW = MOMENT + timedelta(hours=1)
LAND_OWNER = Rules(base="main", land="owner", commands=("true",))
# A call of the merge agent for a reason of its own, on the checks' base T1.
CALL = replace(READ, verdict="call", why="The phone layout needs the owner's eye.")
# The second answer of the merge agent that Lem could not record, on T1.
UNUSABLE = replace(
    READ, verdict=None, attempts=2, why="the reply has no verdict line", no_answer=False
)
# A read of the same tip on the moved base T2 that says merge.
MERGE_ON_MOVED = replace(
    READ, base=MOVED, base_tree=MOVED_TREE, base_call="safe", why="Only docs moved."
)
# Origin's base after a third task merged: T3.
THIRD = "3" * 40
THIRD_TREE = "4" * 40
T1 = MergeBasis(tree=TREE, base=BASE, land="agent")
T2 = MergeBasis(tree=MOVED_TREE, base=MOVED, land="agent")
T3 = MergeBasis(tree=THIRD_TREE, base=THIRD, land="agent")
# The reason the owner reads when an earlier read of the tip called him.
EARLIER = "an earlier read of the merge agent of this tip called the owner"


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


def kinds(found: Look) -> list[tuple[str, str]]:
    """The kinds and keys of the rows that wait for the owner on the look `found`."""
    return [(row.kind, row.key) for row in waiting.rows((found,), now=NOW)]


def facts_of(found: Look) -> source.RowFacts:
    """What the Inbox reads of the owner's one merge row on the look `found`."""
    rows = [row for row in waiting.rows((found,), now=NOW) if row.kind == "merge"]
    assert len(rows) == 1
    return source.RowFacts(row=rows[0], look=found, claude="the-session", now=NOW)


def question(found: Look) -> Wait | None:
    """The Inbox's wait of the owner's merge row on the look `found`: its question and the
    digest of the review it asks about, which decides a withdrawal and a new question."""
    return source.wait_of(facts_of(found))


def review(found: Look) -> MergeRead | None:
    """The merge agent's review that the Inbox's question about the merge row shows."""
    return inbox_merges.review_of(facts_of(found))


def stays(record: Record, before: MergeBasis, after: MergeBasis) -> None:
    """The owner's review and merge rows on the base of `before`, and the same rows, the same
    review and the same Inbox question on the moved base of `after`, with no read wake."""
    first = Look(record=record, basis=before)
    moved = Look(record=record, basis=after)
    assert merging.merge_wait(first) == merging.OWNER
    assert merging.merge_wait(moved) == merging.OWNER
    assert kinds(first) == kinds(moved)
    assert [kind for kind, _ in kinds(moved)] == ["review", "merge"]
    shown = review(moved)
    assert shown is not None
    assert shown == review(first)
    asked = question(moved)
    assert asked is not None
    assert asked.asks
    assert asked.review_digest is not None
    assert asked == question(first)
    assert owner_due.due_of(moved) == owner_due.OWNER
    assert not merge_wakes.reads(record, after)
