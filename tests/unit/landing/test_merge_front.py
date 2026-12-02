"""The front of the merge line (`model/landing/merge_front.py`, criteria 4 and 5 of
`docs/plans/2026-11-30-moved-base-does-not-starve-a-task.md`): the oldest approval that still
waits in the line holds it; no other task merges while it does; an approved task behind it
waits and starts no run; a red run, a stop, GitHub's refusal or queue and a park each end it at
once; and the task returns to it at its new proposal after a builder's fix."""

from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Literal
from unittest.mock import Mock

import pytest
from msgspec.structs import replace

from lem.app.landing import front_seen, merge_word, propose_made, reconcile
from lem.kernel.errors import Refusal
from lem.model.criteria import contract
from lem.model.landing import (
    checks_next,
    front_kept,
    merge,
    merge_approval,
    merge_call,
    merge_front,
    merge_standing,
    merge_texts,
    phases,
)
from lem.model.landing.merge_asked import Asked
from lem.model.landing.world import Due
from lem.records.holds import Parked
from lem.records.journal.landing import CheckEnd
from lem.records.journal.merge import LandAgain
from lem.records.landing.merge import MergeAccepted, Refused
from lem.records.landing.propose import OwnerMerge, Standing
from lem.records.work import Span
from lem.store import tasks
from unit.landing.merges import (
    BY_MERGER,
    BY_OWNER,
    MOVED,
    MOVED_TREE,
    SUBJECT,
    moved,
    opened,
)
from unit.landing.worlds import BASED, CHECKED, MOMENT, PROPOSED, PULL, READ, TIP
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

LATER = MOMENT + timedelta(minutes=5)
# How a run of the checks ends (`CheckEnd.outcome`).
type Outcome = Literal["passed", "red", "refused", "stopped"]
# origin's base after a merge outside Lem during the run at the front, and the tip of a fix.
AGAIN = "6" * 40
FIX = "7" * 40
WAITS = (
    "task-a holds the front of the merge line: this task's run of the checks on the moved "
    "base starts when task-a has merged or left the front"
)
HELD = (
    "task-a holds the front of the merge line: no other task merges until its run of the "
    "checks on the moved base ends and it merges, or it leaves the front: nothing was merged"
)
# The refusal of the owner's own word for task-c while task-a holds the front.
STANDS = (
    f"{HELD}; the owner's approval of task-c stands, and keeps its place in the merge line "
    "by its moment"
)
STANDS_FIX = "nothing to do: Lem lands task-c after task-a, with no second approval"
SERVER = Asked(by="owner", via="server", standing=True, subject=SUBJECT)
# The merge agent's read of a request on origin's base at `MOVED`.
READ_MOVED = replace(READ, base=MOVED, base_tree=MOVED_TREE)
# The proposal of the round before his newer word, which ended his first approval.
ENDED = OwnerMerge(
    state="ended",
    why="the previous approval does not cover the change on the new base",
)


def named(record: Record, slug: str, status: str = "open") -> Record:
    """The record as the task `slug` in `status`."""
    return replace(record, task=replace(record.task, slug=slug, status=status))


def approved(found: Record, at: datetime = MOMENT) -> Record:
    """The record with the owner's approval standing for its proposed tip since `at`, with
    the reasons and criteria it has now."""
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    digest = merge_texts.digest_of(
        merge_texts.reasons_now(found), contract.mark(found.task)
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
    refused = merge.decide(ready, moved(front="task-a"), BY_MERGER, MOVED_TREE)
    assert isinstance(refused, Refusal), refused
    assert (refused.code, refused.why, refused.fix) == (
        "front",
        HELD,
        "the merge goes on when that run ends: lem land merge task-c then",
    )
    refused = merge.decide(ready, moved(front="task-a"), BY_OWNER, MOVED_TREE)
    assert isinstance(refused, Refusal), refused
    assert (refused.code, refused.why, refused.fix) == ("front", STANDS, STANDS_FIX)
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


def in_round(record: Record, at: datetime, *ends: Outcome) -> Record:
    """The record with its round begun at `at` from `open` (`LandAgain`), and a run of the
    checks of that round ended with each of `ends`, a minute apart after it."""
    landing = record.landing
    assert landing is not None
    begun = LandAgain(at=at, round=landing.round, relands=1)
    runs = tuple(
        CheckEnd(at=at + timedelta(minutes=index), outcome=outcome, say=outcome)
        for index, outcome in enumerate(ends, start=1)
    )
    return replace(record, journal=(*record.journal, begun, *runs))


def test_an_older_approval_back_from_its_fix_waits_for_the_run_that_holds_the_front() -> (
    None
):
    passed = replace(CHECKED, tip=FIX, base=MOVED)
    proposal = replace(PROPOSED, tip=FIX, base=MOVED)
    fixed = rechecked(checked=passed, proposed=proposal, pushed=FIX)
    back = in_round(fixed, MOMENT + timedelta(minutes=1), "red", "passed")
    running = approved(named(rechecking(), "task-b", "landing"), LATER)
    assert merge_front.front((back, running)) == "task-b"
    assert code_of(merge_front.refusal(back, moved(front="task-b"), stands=True)) == (
        "front"
    )
    green = in_round(
        approved(named(rechecked(), "task-b"), LATER),
        LATER + timedelta(minutes=1),
        "passed",
    )
    assert merge_front.front((back, green)) == "task-b"
    assert code_of(merge_front.refusal(back, moved(front="task-b"), stands=True)) == (
        "front"
    )
    landed = named(green, "task-b", "landed")
    assert merge_front.front((back, landed)) == "task-a"
    assert merge_front.front((back, approved(named(opened(), "task-b"), LATER))) == (
        "task-a"
    )
    before = in_round(approved(named(rechecked(), "task-b"), LATER), MOMENT, "passed")
    assert merge_front.front((back, before)) == "task-a"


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


def kept_behind(record: Record, asked: Asked = BY_OWNER) -> Record:
    """The record after `asked` merge was refused because task-a holds the front, with what
    that refusal keeps."""
    seen = moved(front="task-a")
    refused = merge.decide(record, seen, asked, MOVED_TREE)
    assert isinstance(refused, Refusal), refused
    assert refused.code == "front"
    landing = front_kept.kept(record, refused, asked, LATER)
    return record if landing is None else replace(record, landing=landing)


def test_the_owners_word_behind_the_front_stands_and_merges_after_it_with_no_second_word() -> (
    None
):
    kept = kept_behind(task_c())
    landing = kept.landing
    assert landing is not None and landing.proposed is not None
    assert landing.standing == Standing(
        tip=TIP,
        reasons_digest=merge_texts.digest_of(
            landing.proposed.reasons, landing.proposed.contract
        ),
        by_act="board",
        at=LATER,
    )
    assert merge_approval.stands(kept).standing == landing.standing
    assert merge_front.front((kept, rechecking())) == "task-a"
    assert phases.due(kept, moved(front="task-a")).step == "merge"
    assert code_of(merge.decide(kept, moved(front="task-a"), SERVER, MOVED_TREE)) == (
        "front"
    )
    landed = named(rechecking(), "task-a", "landed")
    assert merge_front.front((landed, kept)) == "task-c"
    found = merge.decide(kept, moved(front="task-c"), SERVER, MOVED_TREE)
    assert isinstance(found, merge_call.Merging), found
    again = {"base": AGAIN, "base_tree": "8" * 40}
    assert phases.due(kept, moved(front="task-c", **again)).step == "start"
    assert phases.due(kept, moved(front="task-a", **again)) == Due(
        step="wait", why=WAITS
    )


def test_only_the_owners_own_word_behind_the_front_is_kept_and_it_keeps_its_moment() -> (
    None
):
    ready = task_c()
    assert kept_behind(ready, BY_MERGER) == ready
    kept = kept_behind(ready)
    assert kept_behind(kept) == kept
    assert kept_behind(kept, replace(BY_OWNER, via="server")) == kept
    refused = merge.decide(kept, moved(front="task-a"), SERVER, MOVED_TREE)
    assert isinstance(refused, Refusal)
    assert front_kept.kept(kept, refused, SERVER, LATER) is None
    other = Refusal("base", "the base moved", "lem land next task-c")
    assert front_kept.kept(ready, other, BY_OWNER, LATER) is None


def test_the_owners_word_behind_the_front_answers_a_refusal_kept_for_its_tip() -> None:
    github = Refused(
        tip=TIP,
        source="github",
        kind="rule",
        line="a required check failed",
        by="merger",
        at=MOMENT,
    )
    kept = kept_behind(replace_landing(task_c(), refused=github))
    assert kept.landing is not None and kept.landing.standing is not None
    assert kept.landing.refused is None
    assert merge_front.waits(kept)
    old = replace(github, tip=FIX)
    other = kept_behind(replace_landing(task_c(), refused=old))
    assert other.landing is not None and other.landing.refused == old


def replace_landing(record: Record, **fields: object) -> Record:
    """The record with the landing's `fields` set."""
    landing = record.landing
    assert landing is not None
    return replace(record, landing=replace(landing, **fields))


def code_of(found: object) -> str:
    """The code of a refusal; a case fails on anything else."""
    assert isinstance(found, Refusal), found
    return found.code


def test_the_merge_writes_the_owners_word_behind_the_front_as_his_approval() -> None:
    ready = task_c()
    seen = moved(front="task-a")
    refused = merge.decide(ready, seen, BY_OWNER, MOVED_TREE)
    assert isinstance(refused, Refusal)
    written: list[Record] = []
    context = Mock(world=seen)
    context.write.side_effect = lambda record, change: written.append(change(record))
    assert reconcile.kept(context, ready, refused, BY_OWNER) is refused
    (after,) = written
    assert after.landing is not None and after.landing.standing is not None
    assert after.landing.standing.at == seen.now
    written.clear()
    merger = merge.decide(ready, seen, BY_MERGER, MOVED_TREE)
    assert isinstance(merger, Refusal)
    assert reconcile.kept(context, ready, merger, BY_MERGER) is merger
    assert written == []


def test_the_owners_word_on_an_approval_behind_the_front_names_it_and_says_it_stands() -> (
    None
):
    second = approved(named(opened(), "task-d"), LATER)
    seen = moved(front="task-a")
    due = phases.due(second, seen)
    context = Mock(record=second, world=seen)
    with pytest.raises(Refusal) as refused:
        merge_word.admits(BY_OWNER, context, due)
    assert (refused.value.code, refused.value.why, refused.value.fix) == (
        "front",
        (
            f"{HELD}; the owner's approval of task-d stands, and keeps its place in the "
            "merge line by its moment"
        ),
        "nothing to do: Lem lands task-d after task-a, with no second approval",
    )
    assert merge_word.admits(BY_MERGER, context, due) is False
    alone = moved()
    assert merge_word.admits(
        BY_OWNER, Mock(record=second, world=alone), phases.due(second, alone)
    )
    hold = Parked(since=LATER)
    parked = replace(second, task=replace(second.task, hold=hold))
    held = phases.due(parked, seen)
    assert held.step == "wait"
    assert merge_word.admits(BY_OWNER, Mock(record=parked, world=seen), held) is False


def test_his_word_in_the_second_of_the_proposal_that_ended_the_older_holds_the_front() -> (
    None
):
    first = task_a()
    landing = first.landing
    assert landing is not None and landing.proposed is not None
    ended = replace(landing.proposed, owner_merge=ENDED, at=LATER)
    judged = propose_made.opened(first, made=ended, pull=PULL, approval=None)
    assert judged.landing is not None and judged.landing.standing is None
    assert merge_approval.stands(judged).standing is None
    refused = merge.decide(judged, moved(), BY_OWNER, MOVED_TREE)
    assert code_of(refused) == "base"
    assert isinstance(refused, Refusal)
    kept = merge_standing.kept(judged, refused, BY_OWNER, ended.at)
    assert kept is not None
    held, stands = kept
    assert stands is not None and stands.at == ended.at
    again = replace_landing(judged, refused=held, standing=stands)
    assert merge_approval.stands(again).standing == stands
    running = replace_landing(
        named(again, "task-a", "landing"),
        phase="preparing",
        based=replace(BASED, base=MOVED),
        checked=replace(CHECKED, base=MOVED),
    )
    assert merge_front.front((task_c(), running)) == "task-a"
    code = code_of(merge.decide(task_c(), moved(front="task-a"), BY_MERGER, MOVED_TREE))
    assert code == "front"
    green = replace_landing(named(running, "task-a"), phase="open")
    seen = moved(front="task-a")
    assert merge.due(green, seen).by == "owner"
    found = merge.decide(green, seen, SERVER, MOVED_TREE)
    assert isinstance(found, merge_call.Merging), found
