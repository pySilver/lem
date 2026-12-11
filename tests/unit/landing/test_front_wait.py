"""The next step of an approved task behind the front of the merge line
(`model/landing/merge.py`, `due`; `model/landing/merge_front.py`): while another task holds the
front, `lem land next` gives the wait that names it in place of each merge step, the merge verb
is still taken beside that wait and meets the front's refusal, and a gap a read names stays the
session's step."""

from datetime import timedelta
from functools import partial
from typing import TYPE_CHECKING
from unittest.mock import Mock

from msgspec.structs import replace

from lem.app.landing import frame, merge_step, merge_word
from lem.model.landing import merge, merge_front, phases
from lem.model.landing.merge_asked import Asked
from lem.model.landing.world import Rules
from unit.landing.merges import BY_MERGER, BY_OWNER, SUBJECT, code_of, moved, opened
from unit.landing.test_review_stop_front import (
    READ_MOVED,
    approved,
    named,
    rechecking,
)
from unit.landing.worlds import CHECKED, MOMENT, PROPOSED, TIP

if TYPE_CHECKING:
    from lem.model.landing.world import Due, World
    from lem.records.record import Record

FRONT = "review-rounds"
YOUNGER = "wemake-limits"
# The front's words that `lem land next` of the younger task says.
HOLDS = f"{FRONT} holds the front of the merge line"
LAND_OWNER = Rules(base="main", land="owner", commands=("true",))
# The server's merge of the owner's approval that stands.
BY_SERVER = Asked(by="owner", via="server", tip=TIP, standing=True, subject=SUBJECT)
# The merge agent's read on the moved base: a call that names a gap a builder can close.
GAP_READ = replace(READ_MOVED, verdict="call", gap="the export names no date")


def front_task() -> Record:
    """`review-rounds`, approved first, in its run of the checks on the moved base."""
    return named(rechecking(), FRONT, "landing")


def younger() -> Record:
    """`wemake-limits`, open, its checks passed on the moved base with the merge agent's read
    there that says merge, and the owner's approval an hour after that of `review-rounds`."""
    record = opened(checked=replace(CHECKED, base=moved().base), reads=(READ_MOVED,))
    return approved(named(record, YOUNGER), MOMENT + timedelta(hours=1))


def line(record: Record, **fields: object) -> World:
    """The moved base, with the task that holds the front of the merge line of the two."""
    holder = merge_front.front((front_task(), record))
    return moved(front=holder, **fields)


def waits_behind(found: Due) -> None:
    """`found` is the wait that names the task at the front, and no merge."""
    assert found.step == "wait", found
    assert HOLDS in found.why
    assert found.by is None
    assert not found.standing


def test_the_merge_agents_merge_waits_behind_the_task_at_the_front() -> None:
    record = younger()
    world = line(record)
    assert world.front == FRONT
    waits_behind(phases.due(record, world))
    found = phases.due(record, moved(front=None))
    assert (found.step, found.by) == ("merge", "merger")


def test_the_owners_standing_merge_waits_behind_the_task_at_the_front() -> None:
    record = younger()
    world = line(record, rules=LAND_OWNER)
    assert world.front == FRONT
    waits_behind(phases.due(record, world))
    found = phases.due(record, moved(front=None, rules=LAND_OWNER))
    assert (found.step, found.by, found.standing) == ("merge", "owner", True)
    assert "the board's server merges it" in found.why


def test_his_merge_meets_the_fronts_refusal_and_never_not_due() -> None:
    record = younger()
    world = line(record, rules=LAND_OWNER)
    context = frame.Context(ports=Mock(), workspace=Mock(), record=record, world=world)
    for asked in (BY_OWNER, BY_SERVER, BY_MERGER):
        hooks = merge_step.Hooks(admits=partial(merge_word.admits, asked))
        merge_step.allowed(context, merge.STEP, hooks)
    tree = world.base_tree
    assert code_of(merge.decide(record, world, BY_OWNER, tree)) == merge_front.CODE


def test_a_gap_the_read_names_stays_the_sessions_step_behind_the_front() -> None:
    careful = replace(PROPOSED, careful=True)
    record = named(
        opened(
            checked=replace(CHECKED, base=moved().base),
            reads=(GAP_READ,),
            proposed=careful,
        ),
        YOUNGER,
    )
    world = line(record)
    assert world.front == FRONT
    found = phases.due(record, world)
    assert found.step == "gap", found
