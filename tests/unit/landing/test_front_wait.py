"""The merge of an approved task behind the front of the merge line (`model/landing/merge.py`,
`model/landing/merge_front.py`): while another task holds the front, the merge verb, the owner's,
the server's or the merge agent's, is still taken and meets the front's refusal, never a step
that is not due."""

from datetime import timedelta
from functools import partial
from typing import TYPE_CHECKING
from unittest.mock import Mock

from msgspec.structs import replace

from lem.app.landing import frame, merge_step, merge_word
from lem.kernel.errors import Refusal
from lem.model.landing import front_kept, merge, merge_call, merge_front
from lem.model.landing.merge_asked import Asked
from lem.model.landing.world import Rules
from unit.landing.merges import (
    BY_MERGER,
    BY_OWNER,
    SUBJECT,
    code_of,
    facing,
    moved,
    opened,
)
from unit.landing.test_review_stop_front import (
    READ_MOVED,
    approved,
    named,
    rechecking,
)
from unit.landing.worlds import CHECKED, MOMENT, TIP

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

FRONT = "review-rounds"
YOUNGER = "wemake-limits"
LAND_OWNER = Rules(base="main", land="owner", commands=("true",))
# The server's merge of the owner's approval that stands.
BY_SERVER = Asked(by="owner", via="server", tip=TIP, standing=True, subject=SUBJECT)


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
    holder = merge_front.front((front_task(), record), land="agent")
    return moved(front=holder, **fields)


def test_his_merge_meets_the_fronts_refusal_and_never_not_due() -> None:
    record = younger()
    world = line(record, rules=LAND_OWNER)
    context = frame.Context(ports=Mock(), workspace=Mock(), record=record, world=world)
    for asked in (BY_OWNER, BY_SERVER, BY_MERGER):
        hooks = merge_step.Hooks(admits=partial(merge_word.admits, asked))
        merge_step.allowed(context, merge.STEP, hooks)
    tree = world.base_tree
    assert code_of(merge.decide(record, world, BY_OWNER, tree)) == merge_front.CODE

    # GitHub can take longer than the owner. His word holds the same place in
    # line while a required job runs. A worker cannot grant that approval.
    waiting = opened()
    ready = facing(rules=LAND_OWNER)
    assert ready.pull and waiting.landing
    for status in ("BLOCKED", "UNKNOWN"):
        checks = replace(ready, pull=replace(ready.pull, merge_status=status))
        here = frame.Context(
            ports=Mock(), workspace=Mock(), record=waiting, world=checks
        )
        hooks = merge_step.Hooks(admits=partial(merge_word.admits, BY_OWNER))
        merge_step.allowed(here, merge.STEP, hooks)
        refused = merge.decide(waiting, checks, BY_OWNER, ready.base_tree)
        assert isinstance(refused, Refusal) and refused.code == "github-checks"
        assert front_kept.kept(waiting, refused, BY_MERGER, MOMENT) is None
        held = front_kept.kept(waiting, refused, BY_OWNER, MOMENT)
        assert held and held.standing and held.standing.proof == BY_OWNER.proof
        saved = replace(waiting, landing=held)
        assert merge.due(saved, checks).step == "wait"
        clean = replace(ready, pull=replace(ready.pull, merge_status="CLEAN"))
        assert merge.due(saved, clean).standing
        assert isinstance(
            merge.decide(saved, clean, BY_SERVER, clean.base_tree), merge_call.Merging
        )
