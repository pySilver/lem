"""The "no session" row of an open task whose merge waits for its own session (`need.needs_agent`):
while the merge agent reads it, after a read asked another round for the moved base, and while
the builder of a gap works; never while the board's server merges it or it waits behind the task
at the front of the merge line. After GitHub refused the merge agent's merge for a conflict, the
new round is the session's, and no merge waits for the owner."""

from datetime import timedelta
from typing import TYPE_CHECKING, Literal

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.landing import reconcile
from lem.kernel.errors import Refusal
from lem.model.landing import taker
from lem.model.landing.merge_standing import kept
from lem.model.landing.world import Due
from lem.model.owner import due, merges, merging, waiting
from lem.model.owner.looks import Look, MergeBasis, Session
from lem.model.task import span_forms
from lem.records.landing.propose import GapRound
from lem.records.work import Span
from unit.landing.merges import BY_OWNER
from unit.owner.looked import (
    BASE,
    TIP,
    TREE,
    gone,
    live,
    opened,
    proposed,
    read,
    refused,
    seen,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.owner.merging import Wait

# Two minutes and more after the session and the task opened.
NOW = MOMENT + timedelta(hours=1)
NO_SESSION = [("session", "session:gift-note")]
GAP = "No test runs the new verb restart; add one that asserts the new pid."
MOVED = "d" * 40


def rows(found: Look) -> list[tuple[str, str]]:
    return [(row.kind, row.key) for row in waiting.rows((found,), now=NOW)]


def another_round() -> Look:
    """An open task whose merge agent said `Base: another round.` for the moved base."""
    round_read = replace(
        read("merge"), base=MOVED, base_call="another round", why="it renamed f."
    )
    return opened(proposed=proposed(), reads=(round_read,))


def gap_at_work() -> Look:
    """An open careful task whose read names a gap, while the builder of that gap works."""
    proposal = replace(proposed(), careful=True)
    named = replace(read("call", why=f"Gap: {GAP}"), gap=GAP)
    gap_round = GapRound(tip=TIP, gap=GAP, at=MOMENT)
    found = opened(proposed=proposal, reads=(named,), gap_round=gap_round).record
    works = (Span(name="builder", job=span_forms.GAP_JOB, start=MOMENT),)
    found = replace(found, task=replace(found.task, spans=works))
    basis = MergeBasis(tree=TREE, base=BASE, land="agent")
    return Look(record=found, basis=basis)


def behind_the_front() -> Look:
    """An open task whose owner's merge stands on a moved base, behind task-a at the front of
    the merge line."""
    record = opened(proposed=proposed()).record
    base_moved = Refusal("base", "the base moved", "read the moved base")
    held = kept(record, base_moved, BY_OWNER, MOMENT)
    assert held is not None
    stands = reconcile.stood(record, held=held)
    basis = MergeBasis(tree=MOVED, base=MOVED, front="task-a")
    return Look(record=stands, basis=basis)


def merged_by_server() -> Look:
    """An open task whose read says merge, which the board's server merges."""
    return opened(proposed=proposed(), reads=(read("merge"),))


@pytest.mark.parametrize(
    "made", [another_round, gap_at_work], ids=["another round", "the gap's builder"]
)
def test_an_open_task_that_waits_for_its_gone_session_shows_no_session(
    made: Callable[[], Look],
) -> None:
    found = made()
    assert merging.merge_wait(found) == "relands"
    assert rows(seen(found, session=gone())) == NO_SESSION
    assert rows(seen(found, session=live())) == []
    early = Session(live=False, since=NOW - timedelta(minutes=1))
    assert rows(seen(found, session=early)) == []


@pytest.mark.parametrize(
    ("made", "wait"),
    [(merged_by_server, "merges"), (behind_the_front, "front")],
    ids=["the server merges it", "it waits behind the front"],
)
def test_an_open_task_that_waits_for_no_session_of_its_own_gets_no_row(
    made: Callable[[], Look], wait: Wait
) -> None:
    found = made()
    assert merging.merge_wait(found) == wait
    assert rows(seen(found, session=gone())) == []


def githubs_refusal(kind: Literal["base", "rule"]) -> Look:
    """An open task whose read says merge, after GitHub refused the merge agent's merge of its
    tip: for a conflict (`base`) or by a rule of the base branch (`rule`)."""
    line = "Pull Request has merge conflicts" if kind == "base" else "Required checks"
    kept = replace(refused("github", kind), line=line, by="merger")
    return opened(proposed=proposed(), reads=(read("merge"),), refused=kept)


def test_githubs_conflict_refusal_of_the_merge_agents_merge_is_the_sessions_new_round() -> (
    None
):
    found = githubs_refusal("base")
    assert merging.merge_wait(found) == "relands"
    assert due.due_of(found) == Due(step="start", why="a new round is due")
    assert due.actor_of(found) == taker.SESSION
    assert not due.server_merges(found)
    assert merges.merge_rows(found) == ()


def test_githubs_refusal_by_a_rule_still_waits_for_the_owners_merge() -> None:
    found = githubs_refusal("rule")
    assert due.due_of(found) == due.OWNER
    assert due.actor_of(found) == taker.OWNER
    assert [row.key for row in merges.merge_rows(found)] == ["merge:gift-note"]
