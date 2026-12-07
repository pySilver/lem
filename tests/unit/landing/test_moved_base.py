"""A base that moved under a passed run (`model/landing/base.py`, `checks.py`, `moved_base.py`):
the run counts with no conflict, and the branch goes onto the newest base only before a run that
comes anyway, on a conflict, or in a round that counts a run only there; a read that asks
another round is answered by a passed run of its tip in a later round, after which a fresh
merge agent reads the tip on the base as it is now (`read_round.answered`)."""

from datetime import timedelta
from functools import partial
from typing import TYPE_CHECKING
from unittest.mock import Mock

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.landing import checks_verdict, frame
from lem.model.landing import (
    base,
    begin,
    checks,
    dispatches,
    merge,
    merge_said,
    mergeread,
    phases,
    read_round,
    start,
)
from lem.model.landing.world import Due, Held
from lem.records.landing.checks import Checked
from lem.records.landing.merge import Refused
from lem.records.landing.propose import MergeRead, Standing
from lem.records.landing.start import Started
from unit.landing.worlds import (
    BASE,
    BASED,
    CHECKED,
    MOMENT,
    OPENED,
    PREPARED,
    PROPOSED,
    READ,
    SEEN,
    TIP,
    TREE,
    task,
    world,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.propose import MergeDispatch
    from lem.records.record import Record

# The commit origin's base moved to while the checks ran on `BASE`, and its tree.
MOVED = "4" * 40
MOVED_TREE = "5" * 40
# The tip a repair or a review fix made after the run.
FIXED = "2" * 40
OFF = "the branch is not on origin's base as it is now"
# origin's base at `MOVED`, which the tip does not hold.
MOVED_ON = world(base=MOVED, base_tree=MOVED_TREE, base_in_tip=False)
APPROVAL = Standing(tip=TIP, reasons_digest="d", by_act="board", at=MOMENT)
ROUND = replace(READ, base=MOVED, base_tree=MOVED_TREE, base_call="another round")
# The steps a case of a whole round takes, more than one round of them.
STEPS = 12
# origin's base at `MOVED`, which the tip holds, with the pull request open at the tip.
HOLDING = replace(MOVED_ON, base_in_tip=True, pull=SEEN, remote=TIP)
# A commit of origin's base after `MOVED`, which the tip holds too, and its tree.
LATER = "6" * 40
LATER_TREE = "7" * 40
SEAT = "claude/opus:high"


def started(record: Record, seen: World) -> Record:
    """The record after `start` began the new round of an open task."""
    made = start.decide(record, seen, start.Facts(), conflicting=False)
    assert isinstance(made, Started), made
    return begin.begun(record, made, seen)


def put_on(record: Record, seen: World) -> Record:
    """The record after `base` put the tip, which holds origin's base, on it."""
    assert base.decide(record, seen, base.Facts(ahead=1), "/w") == "onto"
    after = base.After(tip=TIP, tree=TREE, ahead=1)
    return landed(record, based=base.judged(seen, after))


def ran(record: Record, seen: World, at: Moment = MOMENT) -> Record:
    """The record after a passed run of the checks on the tip and origin's base now, of the
    landing's round, begun at `at`."""
    assert record.landing is not None
    run = replace(
        CHECKED,
        base=seen.base,
        base_tree=seen.base_tree,
        round=record.landing.round,
        at=at,
    )
    return landed(record, checked=run)


def proposed(record: Record, seen: World) -> Record:
    """The record after `propose` proposed the tip again on origin's base now: open, the
    reads kept."""
    made = replace(PROPOSED, base=seen.base)
    return replace(landed(record, phase="open", proposed=made), task=record.task)


def landed(record: Record, **fields: object) -> Record:
    """The record with `fields` over its landing."""
    assert record.landing is not None
    return replace(record, landing=replace(record.landing, **fields))


ROUND_STEPS: dict[str, Callable[[Record, World], Record]] = {
    "start": started,
    "base": put_on,
    "checks": ran,
    "propose": proposed,
}


def test_a_passed_run_on_a_base_that_moved_with_no_conflict_goes_on_to_the_proposal() -> (
    None
):
    record = task(**PREPARED)
    assert base.holds(record, MOVED_ON) == Held(why=base.STAYS)
    assert checks.holds(record, MOVED_ON) == Held(why="the checks passed on this tip")
    unread = task(**{**PREPARED, "reviews": (), "filed": ()})
    assert phases.due(unread, MOVED_ON).step == "read"
    assert phases.due(task(**{**PREPARED, "filed": ()}), MOVED_ON).step == "file"
    assert phases.due(record, MOVED_ON).step == "propose"


def test_a_first_run_a_repair_and_a_review_fix_each_go_onto_the_newest_base_first() -> (
    None
):
    first = task(**{**PREPARED, "checked": None})
    red = task(**{**PREPARED, "checked": replace(CHECKED, outcome="red")})
    reviewed = task(**PREPARED)
    fixed = replace(MOVED_ON, tip=FIXED)
    why = f"{OFF}: no passed run of the checks covers the tip, so the next run is on it"
    for record, seen in ((first, MOVED_ON), (red, fixed), (reviewed, fixed)):
        assert base.holds(record, seen) == Due(step="base", why=why)
        assert phases.due(record, seen).step == "base"


def test_a_conflict_with_the_newest_base_takes_the_rebase_and_a_run_on_it() -> None:
    record = task(**PREPARED)
    clash = replace(MOVED_ON, base_conflict=True)
    assert base.holds(record, clash) == Due(
        step="base", why=f"{OFF}: git's merge of the tip onto it has a conflict"
    )
    rebased = task(
        **{**PREPARED, "based": replace(BASED, tip=FIXED, base=MOVED, before=TIP)}
    )
    after = replace(MOVED_ON, tip=FIXED, base_in_tip=True)
    assert isinstance(base.holds(rebased, after), Held)
    assert phases.due(rebased, after).step == "checks"


def test_another_round_of_the_merge_agent_runs_on_the_newest_base() -> None:
    asked = {**PREPARED, "proposed": PROPOSED, "reads": (ROUND,)}
    record = task(**asked)
    why = f"{OFF}: the merge agent's read asked another round on origin's base as it is now"
    assert base.holds(record, MOVED_ON) == Due(step="base", why=why)
    holding = replace(MOVED_ON, base_in_tip=True)
    assert base.holds(record, holding) == Due(step="base", why=why)
    onto = {**asked, "based": replace(BASED, base=MOVED)}
    assert isinstance(base.holds(task(**onto), holding), Held)
    assert phases.due(task(**onto), holding).step == "checks"
    ran = task(**{**onto, "checked": replace(CHECKED, base=MOVED)})
    assert phases.due(ran, holding).step == "propose"


def test_an_approval_that_stands_counts_a_run_only_on_the_newest_base_until_a_red_recheck() -> (
    None
):
    record = task(**{**PREPARED, "standing": APPROVAL})
    why = f"{OFF}: the owner's approval stands, and its run is on origin's base as it is now"
    assert base.holds(record, MOVED_ON) == Due(step="base", why=why)
    red = Refused(tip=TIP, source="lem", kind="rule", by="owner", line="red", at=MOMENT)
    repairing = task(**{**PREPARED, "standing": APPROVAL, "refused": red})
    assert base.holds(repairing, MOVED_ON) == Held(why=base.STAYS)
    assert phases.due(repairing, MOVED_ON).step == "propose"


def walked(
    record: Record,
    seen: World,
    steps: dict[str, Callable[[Record, World], Record]] = ROUND_STEPS,
) -> tuple[list[str], Record]:
    """The steps `phases.due` names on `seen`, each applied, up to the first that is not a
    step of a round, and the record then."""
    named: list[str] = []
    for _ in range(STEPS):
        due = phases.due(record, seen)
        named.append(due.step)
        if due.step not in steps:
            break
        record = steps[due.step](record, seen)
    return named, record


def sent(record: Record, base_of: str) -> tuple[Record, MergeDispatch]:
    """The record with the merge agent started on the tip and `base_of` in the landing's
    round, and that start."""
    landing = record.landing
    assert landing is not None
    made = dispatches.started(landing, (TIP, base_of, SEAT), MOMENT)
    if made in landing.dispatches:
        return record, made
    return landed(record, dispatches=(*landing.dispatches, made)), made


def replied(record: Record, *, moved: bool, reply: str | None = None) -> Record:
    """The record with the read of a fresh merge agent's `reply` to the brief of the tip on
    `MOVED`, recorded as `lem land merge-review` records it."""
    started_on, made = sent(record, MOVED)
    briefed = mergeread.Briefed(
        tip=TIP,
        base=MOVED,
        base_tree=MOVED_TREE,
        moved=moved,
        by=SEAT,
        brief=made.brief,
        dispatch=made.number,
    )
    read = mergeread.decide(started_on, briefed, reply, MOMENT)
    assert isinstance(read, MergeRead), read
    assert started_on.landing is not None
    return landed(started_on, reads=(*started_on.landing.reads, read))


def asked(record: Record) -> Record:
    """The record with the read of the tip on `MOVED` that says another round, which answers
    a start of the merge agent of the landing's round."""
    started_on, made = sent(record, MOVED)
    assert started_on.landing is not None
    read = replace(ROUND, dispatch=made.number)
    return landed(started_on, reads=(*started_on.landing.reads, read))


@pytest.mark.parametrize(
    "record",
    [
        task("open", **{**OPENED, "reads": (READ, ROUND)}),
        asked(task("open", **{**OPENED, "reads": (READ,)})),
    ],
    ids=["a read of no dispatch on record", "a read of its dispatch"],
)
def test_another_round_on_a_tip_that_holds_the_new_base_is_named_once(
    record: Record,
) -> None:
    # The tip holds origin's base at `MOVED`, its checks ran on `BASE`, and the merge
    # agent's read of the tip on `MOVED` says another round.
    named, after = walked(record, HOLDING)
    assert named == ["start", "base", "checks", "propose", "merge-review"], named
    assert after.landing is not None
    assert mergeread.another_round(after.landing) is None


def test_two_unusable_answers_on_a_moved_base_take_one_round_and_a_fresh_agent_two_tries() -> (
    None
):
    record = task("open", **OPENED)
    for _ in range(merge_said.TRIES):
        record = replied(record, moved=True)
    assert record.landing is not None
    assert mergeread.another_round(record.landing) == record.landing.reads[-1]
    named, after = walked(record, HOLDING)
    assert named == ["start", "base", "checks", "propose", "merge-review"], named
    first = replied(after, moved=False)
    assert first.landing is not None
    read = first.landing.reads[-1]
    assert (read.attempts, mergeread.settled(read)) == (1, False)
    assert phases.due(first, HOLDING).step == "merge-review"
    second = replied(first, moved=False)
    assert second.landing is not None
    read = second.landing.reads[-1]
    assert (read.verdict, read.base_call, read.attempts) == (None, None, 2)
    due = phases.due(second, HOLDING)
    assert (due.step, due.by) == ("merge", "owner"), due


def test_a_base_back_at_the_tree_of_an_older_safe_read_after_an_answered_round_is_read_again() -> (
    None
):
    safe = replace(READ, base_call="safe", why="Only a document moved.")
    record = asked(task("open", **{**OPENED, "reads": (safe,)}))
    named, after = walked(record, HOLDING)
    assert named[-1] == "merge-review", named
    back = replace(HOLDING, base=LATER, base_tree=TREE)
    assert after.landing is not None
    assert mergeread.latest(after.landing, TREE) is None
    assert mergeread.latest(after.landing) == after.landing.reads[-1]
    assert phases.due(after, back).step == "merge-review"
    assert merge.authority(after, back) == merge.CALLS


@pytest.mark.parametrize(
    "began",
    [MOMENT, MOMENT - timedelta(minutes=1)],
    ids=["in the read's second", "by a clock set back before the read"],
)
def test_a_run_of_the_round_answers_the_read_whatever_its_clock_says(
    began: Moment,
) -> None:
    # origin's base moves on to `LATER`, which the tip holds too, before the round's run.
    later = replace(HOLDING, base=LATER, base_tree=LATER_TREE)
    record = asked(task("open", **{**OPENED, "reads": (READ,)}))
    steps = {**ROUND_STEPS, "checks": partial(ran, at=began)}
    named, after = walked(record, later, steps)
    assert named == ["start", "base", "checks", "propose", "merge-review"], named
    assert after.landing is not None
    assert after.landing.checked is not None
    assert (after.landing.checked.base, after.landing.checked.at) == (LATER, began)


def test_a_run_of_the_reads_own_round_does_not_answer_it_whatever_its_clock_says() -> (
    None
):
    record = asked(task("open", **{**OPENED, "reads": (READ,)}))
    assert record.landing is not None
    read = record.landing.reads[-1]
    same = replace(CHECKED, base=MOVED, round=1, at=MOMENT + timedelta(minutes=1))
    assert not read_round.answered(replace(record.landing, checked=same), read)
    later = replace(same, round=2, at=MOMENT - timedelta(minutes=1))
    assert read_round.answered(replace(record.landing, checked=later), read)
    red = replace(later, outcome="red")
    assert not read_round.answered(replace(record.landing, checked=red), read)
    other = replace(later, tip=FIXED)
    assert not read_round.answered(replace(record.landing, checked=other), read)


# A run as Lem 0.4.18 writes it: no `round`.
OLD_RUN = {
    "tip": TIP,
    "tree": TREE,
    "base": MOVED,
    "base_tree": MOVED_TREE,
    "inputs": CHECKED.inputs,
    "outcome": "passed",
    "criteria_digest": "c" * 64,
    "at": "2026-11-19T10:22:44Z",
}


def test_a_run_of_lem_0_4_18_reads_answers_by_its_base_and_keeps_each_key() -> None:
    run = msgspec.json.decode(msgspec.json.encode(OLD_RUN), type=Checked)
    assert run.round is None
    written = msgspec.json.decode(msgspec.json.encode(run))
    assert written == OLD_RUN
    new = msgspec.json.decode(msgspec.json.encode(replace(run, round=2)))
    assert new == {**OLD_RUN, "round": 2}
    record = asked(task("open", **{**OPENED, "reads": (READ,)}))
    assert record.landing is not None
    read = record.landing.reads[-1]
    assert read_round.answered(replace(record.landing, checked=run), read)
    elsewhere = replace(run, base=BASE, at=MOMENT)
    assert not read_round.answered(replace(record.landing, checked=elsewhere), read)


def test_a_run_of_the_checks_keeps_the_round_of_its_landing(tmp_path: Path) -> None:
    record = task(**{**PREPARED, "round": 3})
    context = frame.Context(
        ports=Mock(),
        workspace=workspace(tmp_path / "checkout"),
        record=record,
        world=world(),
    )
    run = checks_verdict.Evidence(context=context, began=MOMENT).evidence("passed")
    assert (run.round, run.tip, run.at) == (3, TIP, MOMENT)
