"""The front of the merge line (`model/landing/merge_front.py`, criteria 4 and 5 of
`docs/plans/2026-11-30-moved-base-does-not-starve-a-task.md`): the oldest approval that still
waits in the line holds it; no other task merges while it does; an approved task behind it
waits and starts no run; a red run, a stop, GitHub's refusal or queue and a park each end it at
once; and the task returns to it at its new proposal after a builder's fix."""

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.app.landing import front_seen
from lem.kernel.errors import Refusal
from lem.model.criteria import contract
from lem.model.landing import (
    checks_next,
    merge,
    merge_call,
    merge_front,
    merge_standing,
    phases,
)
from lem.model.landing.world import Due
from lem.records.holds import Parked
from lem.records.journal.landing import CheckEnd
from lem.records.landing.merge import MergeAccepted, Refused
from lem.records.landing.propose import Standing
from lem.records.work import Span
from lem.store import tasks
from unit.landing.merges import BY_MERGER, BY_OWNER, MOVED, MOVED_TREE, moved, opened
from unit.landing.worlds import BASED, CHECKED, MOMENT, PROPOSED, READ, TIP
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

LATER = MOMENT + timedelta(minutes=5)
# origin's base after a merge outside Lem during the run at the front, and the tip of a fix.
AGAIN = "6" * 40
FIX = "7" * 40
WAITS = (
    "task-a holds the front of the merge line, as the owner approved it first: this task's "
    "run of the checks on the moved base starts when task-a has merged or left the front"
)
# The merge agent's read of a request on origin's base at `MOVED`.
READ_MOVED = replace(READ, base=MOVED, base_tree=MOVED_TREE)


def named(record: Record, slug: str, status: str = "open") -> Record:
    """The record as the task `slug` in `status`."""
    return replace(record, task=replace(record.task, slug=slug, status=status))


def approved(found: Record, at: datetime = MOMENT) -> Record:
    """The record with the owner's approval standing for its proposed tip since `at`, with
    the reasons and criteria it has now."""
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    digest = merge_standing.digest_of(
        merge_standing.reasons_now(found), contract.mark(found.task)
    )
    standing = Standing(
        tip=landing.proposed.tip, reasons_digest=digest, by_act="board", at=at
    )
    return replace(found, landing=replace(landing, standing=standing))


def task_a(**landing: object) -> Record:
    """`task-a`, open, its checks passed on `BASE`, approved first."""
    return approved(named(opened(**landing), "task-a"))


def task_c() -> Record:
    """`task-c`, open, its checks passed on `MOVED`, with the merge agent's read of it there."""
    record = opened(checked=replace(CHECKED, base=MOVED), reads=(READ_MOVED,))
    return named(record, "task-c")


def rechecking(**landing: object) -> Record:
    """`task-a` in its recheck on `MOVED`: landing, preparing, its branch on `MOVED`."""
    fields = {
        "phase": "preparing",
        "based": replace(BASED, base=MOVED),
        "checked": replace(CHECKED, base=MOVED),
        **landing,
    }
    return approved(named(opened(**fields), "task-a", "landing"))


def rechecked(**landing: object) -> Record:
    """`task-a`, open again after its recheck passed on `MOVED`: the server merges it next."""
    found = rechecking(**landing)
    landing_now = found.landing
    assert landing_now is not None
    opened_again = replace(landing_now, phase="open")
    return named(replace(found, landing=opened_again), "task-a")


def merges(record: Record, holder: str | None) -> Refusal | merge_call.Merging:
    """The owner's merge of `task-c` on origin's base at `MOVED`, with `holder` at the front."""
    return merge.decide(record, moved(front=holder), BY_OWNER, MOVED_TREE)


def test_two_approvals_on_a_moved_base_run_one_at_a_time_in_the_order_he_gave_them() -> (
    None
):
    first = task_a()
    second = approved(named(opened(), "task-d"), LATER)
    assert merge_front.front((second, first)) == "task-a"
    seen = moved(front="task-a")
    assert phases.due(second, seen) == Due(step="wait", why=WAITS)
    assert phases.due(first, seen) == Due(
        step="start", why="the approval stands: rebase and run the checks again"
    )
    landed = named(first, "task-a", "landed")
    assert merge_front.front((landed, second)) == "task-d"
    assert phases.due(second, moved(front="task-d")).step == "start"
    assert phases.due(second, moved()).step == "start"


def test_the_run_at_the_front_holds_back_every_other_merge_until_it_merges() -> None:
    ready = task_c()
    assert merge_front.front((rechecking(), ready)) == "task-a"
    for asked in (BY_OWNER, BY_MERGER):
        refused = merge.decide(ready, moved(front="task-a"), asked, MOVED_TREE)
        assert isinstance(refused, Refusal), refused
        assert (refused.code, refused.why, refused.fix) == (
            "front",
            (
                "task-a holds the front of the merge line: the owner approved it first, and "
                "no other task merges until its run of the checks on the moved base ends and "
                "it merges, or it leaves the front: nothing was merged"
            ),
            "the merge goes on when that run ends: lem land merge task-c then",
        )
    assert merge_front.refusal(task_a(), moved(front="task-a")) is None
    landed = named(rechecking(), "task-a", "landed")
    assert merge_front.front((landed, ready)) is None
    assert isinstance(merges(ready, None), merge_call.Merging)


def test_a_merge_outside_lem_during_the_run_at_the_front_runs_it_again_still_at_the_front() -> (
    None
):
    running = rechecking()
    again = moved(base=AGAIN, base_tree="8" * 40, base_in_tip=False, front="task-a")
    due = phases.due(running, again)
    assert due.step == "base"
    assert "the owner's approval stands" in due.why
    assert merge_front.front((running, task_c())) == "task-a"


def test_a_red_run_at_the_front_lets_the_next_merge_and_its_fix_returns_at_the_proposal() -> (
    None
):
    ready = task_c()
    red = replace(CHECKED, base=MOVED, outcome="red")
    stop = Refused(tip=TIP, source="lem", kind="rule", by="owner", line="red", at=LATER)
    failed = rechecking(checked=red, refused=stop)
    assert merge_front.front((failed, ready)) is None
    assert isinstance(merges(ready, None), merge_call.Merging)
    passed = replace(CHECKED, tip=FIX, base=MOVED)
    repaired = rechecking(checked=passed, refused=stop)
    assert merge_front.front((repaired, ready)) is None
    proposal = replace(PROPOSED, tip=FIX, base=MOVED)
    carried = rechecked(checked=passed, proposed=proposal, pushed=FIX)
    assert carried.landing is not None and carried.landing.standing is not None
    assert carried.landing.standing.tip == FIX
    assert merge_front.front((carried, ready)) == "task-a"


def stopped_at_the_gate(record: Record) -> Record:
    """The record with its newest run of the round stopped at the load gate."""
    end = CheckEnd(at=LATER, outcome="stopped", say="the checks were stopped")
    return replace(record, journal=(*record.journal, end))


@pytest.mark.parametrize("ends", ["stopped", "github", "queued", "parked"])
def test_each_condition_that_ends_the_front_lets_the_next_merge_go(ends: str) -> None:
    running = rechecked()
    if ends == "stopped":
        out = stopped_at_the_gate(rechecking())
    elif ends == "github":
        refused = Refused(
            tip=TIP,
            source="github",
            kind="rule",
            line="a required check failed",
            by="owner",
            at=LATER,
        )
        out = rechecked(refused=refused)
    elif ends == "queued":
        queued = MergeAccepted(tip=TIP, by="owner", via="server", queued="2", at=LATER)
        out = rechecked(accepted=queued)
    else:
        hold = Parked(since=LATER)
        out = replace(running, task=replace(running.task, hold=hold))
    assert merge_front.front((running, task_c())) == "task-a"
    assert merge_front.front((out, task_c())) is None
    assert isinstance(merges(task_c(), merge_front.front((out,))), merge_call.Merging)


def test_a_run_begun_after_a_stop_holds_the_front_again() -> None:
    out = stopped_at_the_gate(rechecking())
    assert merge_front.stopped(out)
    span = Span(name="checks", start=LATER + timedelta(minutes=1))
    again = replace(out, task=replace(out.task, spans=(*out.task.spans, span)))
    assert not merge_front.stopped(again)
    assert merge_front.front((again, task_c())) == "task-a"
    before = replace(span, start=MOMENT)
    old = replace(out, task=replace(out.task, spans=(before,)))
    assert merge_front.stopped(old)


def test_a_task_with_no_approval_never_holds_the_front() -> None:
    assert merge_front.front((task_c(), named(opened(), "task-b"))) is None
    assert merge_front.front(()) is None


def test_the_line_after_a_run_names_the_task_at_the_front() -> None:
    after = checks_next.After(due=Due(step="wait", why=WAITS), base=MOVED)
    assert checks_next.line("task-d", after) == (
        f"task-d: the checks passed; the landing waits: {WAITS}"
    )


def test_an_open_pull_requests_world_names_the_task_at_the_front(
    tmp_path: Path,
) -> None:
    state = here_of(tmp_path).where.state
    tasks.create(state, task_a())
    ready = tasks.create(state, task_c())
    world = moved()
    assert front_seen.gathered(state, ready, world).front == "task-a"
    preparing = rechecking()
    assert front_seen.gathered(state, preparing, world) is world
