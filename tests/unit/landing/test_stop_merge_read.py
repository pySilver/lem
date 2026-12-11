"""The merge after the owner's stop answer waits for the merge agent's read
(`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 2; criteria 1 and 3): the
approval that his answer "merge with the findings filed" granted stands only while the merge
agent's newest settled read of the proposed tip says merge and no earlier read of it called him
(`merge_approval_keys.merge_read`), and every reader of an approval asks that one rule: the
board's server merges it in his name on a read that says merge, and a read that calls him holds
it, so the merge question comes to him, the merge line passes the task by and a moved base sends
it to no new round, in a task that runs with the owner too. An approval of any other act keeps
today's rule. The merge agent's facts
name his answer, the reasons it listed and each must-fix he accepted with its item."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.model.landing import (
    merge_approval,
    merge_approval_keys,
    merge_asked,
)
from lem.model.owner import merging
from lem.model.owner.looks import Look, MergeBasis
from lem.model.task import merge_mark
from lem.records.landing.record import Landing
from unit.landing.merges import BY_MERGER
from unit.landing.notes_in_order import (
    answered,
    merge_read,
    opened,
    stopped_alone,
)
from unit.landing.test_stop_merge import (
    AFTER,
    ANSWERED,
    TIP,
    after_items,
    stopped,
)
from unit.landing.worlds import BASE, TREE

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

# The owner's standing merge as the board's server asks it.
STANDING = replace(BY_MERGER, by="owner", standing=True)


def approved_alone() -> Record:
    """The autonomous task export-notes-in-order, stopped at round 3, merged on the owner's
    answer, with Lem's own mark, and proposed: his approval from the answer is on record, and
    no merge agent read the proposed tip yet."""
    record = merge_mark.autonomous(stopped_alone(), ANSWERED)
    proposal = opened(answered(record, ANSWERED), after_items())
    standing = (proposal.landing or Landing()).standing
    assert standing is not None
    assert standing.by_act == merge_approval_keys.STOP_ANSWER
    return proposal


def owner_answered() -> Record:
    """The task of PR 242, run with the owner, stopped at round 3, merged on his answer and
    proposed: his approval from the answer is on record, and no merge agent read the proposed
    tip yet."""
    proposal = opened(answered(stopped(TIP)), after_items())
    assert (proposal.landing or Landing()).standing is not None
    return proposal


def facing(**fields: object) -> World:
    """The world of the open pull request at the proposed tip, with `fields` over it."""
    return after_items(**{"remote": AFTER, **fields})


def look_of(record: Record, base: str = BASE) -> Look:
    """The list's look at the task, with origin's base at `base`."""
    tree = TREE if base == BASE else "f" * 40
    return Look(record=record, basis=MergeBasis(tree=tree, base=base))


def wait_on(record: Record, base: str = BASE) -> str:
    """Who the merge of the proposal waits for, as the list reads it with origin's base at
    `base` (`merging.proposed_wait`)."""
    return merging.proposed_wait(look_of(record, base), record.landing or Landing())


# ---- the one rule ----


def test_criterion_3_a_read_that_calls_him_holds_his_stop_answer_s_approval() -> None:
    record = owner_answered()
    now = facing()
    assert merge_approval.stands(merge_read(record, "call"), now).standing is None
    # a later read that says merge does not undo an earlier read's call of the same tip
    again = merge_read(merge_read(record, "call"), "merge", minute=21)
    assert merge_approval.stands(again, now).standing is None


# ---- each reader asks the one rule ----


@pytest.mark.parametrize(
    ("verdict", "wait"),
    [(None, "reads"), ("merge", merging.MERGES), ("call", merging.OWNER)],
)
def test_the_merge_waits_for_the_read_then_for_the_server_or_for_the_owner(
    verdict: str | None, wait: str
) -> None:
    record = approved_alone()
    if verdict is not None:
        record = merge_read(record, "merge" if verdict == "merge" else "call")
    assert wait_on(record) == wait


def test_a_standing_merge_prepared_before_the_call_is_refused_under_the_merge_lock() -> (
    None
):
    now = facing()
    said = merge_read(approved_alone(), "merge")
    assert merge_asked.tip_why(said, STANDING, now) is None
    called = merge_read(approved_alone(), "call")
    assert merge_asked.tip_why(called, STANDING, now) == (
        f"no merge of the owner's stands for {AFTER}: {merge_approval_keys.CALLED}"
    )


# ---- the merge agent's facts ----
