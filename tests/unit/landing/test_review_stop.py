"""The run of review rounds that each left a must-fix and the stop it makes
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 2; criteria 1, 2, 3, 4 and 11):
the rule counts every answered review of the change across the task's landings, the third round
in a row with a must-fix stops the task before any fix, round or other step of its landing, the
stop's hold refuses every move but a drop, `lem land stop` puts a cleared hold back, and the
release before reads each record this release writes."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.owner_turns import heard
from lem.app.landing import following, review_changes, review_stop, stop_answer
from lem.app.tasks import building, move, planned, start
from lem.kernel.errors import Refusal
from lem.model.landing import phases, review_run
from lem.model.landing import review_stop as stop_hold
from lem.model.landing.careful import Edits
from lem.model.landing.world import Due
from lem.model.owner import due as owner_due
from lem.model.owner.held import blocked_rows
from lem.model.owner.looks import Look
from lem.model.task import move_write, plan_read, red_base, table
from lem.records.base import Frozen, Moment, Sha
from lem.records.holds import Blocked, BreakerHold, OwnerHold, Parked
from lem.records.journal.task import StateNoted
from lem.records.landing.propose import Standing
from lem.records.landing.record import Landing, StopAnswer
from lem.records.landing.review import Counts, Reviewed
from lem.records.work import Plan
from lem.store import tasks
from unit.landing.worlds import (
    MOMENT,
    OPENED,
    PREPARED,
    REVIEWED,
    SEEN,
    TIP,
    task,
    world,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record
    from lem.records.task import Status
    from lem.store.places import Workspace

SLUG = "fix-the-login"
LINK = f"http://127.0.0.1:4537/studio/repo/inbox/{SLUG}"
STANDING = Standing(tip=TIP, reasons_digest="d", by_act="board", at=MOMENT)
WHY = (
    "the review stopped the task at round 3, after 3 rounds in a row with a must-fix: "
    "11, 9, 2"
)
FIX = (
    f"the owner answers with lem land answer {SLUG} --round 3 repair|merge|drop: repair "
    "once more, merge with the findings filed as backlog items, or drop; the answer carries "
    "his word given after this stop, one whole sentence he typed in the session (--typed "
    "SENTENCE) or his reply in the Inbox (--reply ID)"
)
# The way on of a move that the stop refuses while its hold is not on the task.
UNHELD_FIX = f"lem land stop {SLUG} puts the stop's hold back for the owner's answer; a drop ends it"


def at(minute: int) -> Moment:
    """The moment `minute` minutes after the fixtures' moment."""
    return MOMENT + timedelta(minutes=minute)


def attempt(number: int, must_fix: int | None) -> Reviewed:
    """Review attempt `number`, recorded at minute `number`, that left `must_fix`; None for
    an attempt that no source answered."""
    if must_fix is None:
        return replace(
            REVIEWED,
            attempt=number,
            answered=(),
            findings=(),
            counts=Counts(),
            to_file=(),
            at=at(number),
        )
    return replace(
        REVIEWED, attempt=number, counts=Counts(must_fix=must_fix), at=at(number)
    )


def pr_242(**landing: object) -> Record:
    """The task of PR 242 after its first start over: rounds with 11 and 9 must-fix archived,
    and round 1 of the new landing with 2, with no hold yet."""
    made = task(
        **{
            **PREPARED,
            "filed": (),
            "archived": (attempt(1, 11), attempt(2, 9)),
            "reviews": (attempt(3, 2),),
        }
    )
    return replace(made, landing=replace(made.landing or Landing(), **landing))


def held(record: Record) -> Record:
    """The record with the hold that the record of its newest round put."""
    newest = (record.landing or Landing()).reviews[-1]
    return stop_hold.blocked(record, newest.at)


# ---- the rule ----


def test_criterion_1_the_third_round_in_a_row_stops_the_task_across_a_start_over() -> (
    None
):
    record = pr_242()
    assert review_run.stop(record.landing or Landing()) == review_run.Stop(
        round=3, counts=(11, 9, 2)
    )
    stopped = held(record)
    assert stopped.task.hold == Blocked(why=WHY, fix=FIX, since=at(3))
    assert stopped.task.status == record.task.status
    assert stopped.journal[-1] == StateNoted(
        at=at(3), status="landing", hold="blocked", line=WHY
    )
    # no fix builder and no round 2: the landing names the wait, not the read
    assert phases.due(stopped, world()).step == "wait"
    assert phases.due(stopped, world()).why == f"{WHY}; {FIX}"


def test_criterion_1_the_record_of_the_third_round_puts_the_hold_in_its_own_write() -> (
    None
):
    before = pr_242(reviews=())
    after = review_changes.recorded(
        before, review=attempt(3, 2), world=world(), edits=Edits()
    )
    assert after.task.hold == Blocked(why=WHY, fix=FIX, since=at(3))
    assert (after.landing or Landing()).reviews == (attempt(3, 2),)
    second = review_changes.recorded(
        pr_242(archived=(), reviews=()),
        review=attempt(1, 11),
        world=world(),
        edits=Edits(),
    )
    assert second.task.hold is None


@pytest.mark.parametrize(
    ("counts", "run"),
    [
        ((4, 0, 2, 1), (2, 1)),
        ((11, 9), (11, 9)),
        ((0,), ()),
        ((5, 5, 0), ()),
    ],
)
def test_criterion_2_a_round_with_no_must_fix_ends_the_run(
    counts: tuple[int, ...], run: tuple[int, ...]
) -> None:
    reviews = tuple(attempt(place, one) for place, one in enumerate(counts, start=1))
    landing = Landing(reviews=reviews)
    assert tuple(one.must_fix for one in review_run.run(landing)) == run
    assert review_run.stop(landing) is None
    record = task(**{**PREPARED, "filed": (), "reviews": reviews})
    assert phases.due(record, world()).step != "stop"


def test_criterion_2_every_round_counts_across_landings_in_the_order_of_their_time() -> (
    None
):
    landing = Landing(
        archived=(attempt(1, 4), attempt(2, 0)),
        reviews=(attempt(3, 2), attempt(4, 1)),
    )
    assert review_run.numbered(landing) == tuple(
        review_run.Round(number=place, must_fix=count)
        for place, count in enumerate((4, 0, 2, 1), start=1)
    )
    assert review_run.stop(landing) is None


def test_criterion_3_a_silent_attempt_neither_counts_nor_ends_the_run() -> None:
    reviews = (attempt(1, 3), attempt(2, 2), attempt(3, None), attempt(4, 1))
    landing = Landing(reviews=reviews)
    assert review_run.stop(landing) == review_run.Stop(round=3, counts=(3, 2, 1))
    record = task(**{**PREPARED, "filed": (), "reviews": reviews})
    assert phases.due(held(record), world()).step == "wait"


def test_the_read_of_a_resolution_is_no_round() -> None:
    resolution = replace(attempt(3, 0), of="resolution", scope="resolution")
    landing = Landing(reviews=(attempt(1, 3), attempt(2, 2), resolution))
    assert [one.must_fix for one in review_run.numbered(landing)] == [3, 2]
    assert review_run.stop(landing) is None


def test_an_answer_of_the_owner_on_its_round_lifts_the_stop_and_the_next_round_stops_again() -> (
    None
):
    answer = StopAnswer(round=3, answer="repair", at=at(4))
    answered = pr_242(answers=(answer,))
    assert review_run.stop(answered.landing or Landing()) is None
    assert phases.due(answered, world()).step == "review-fix"
    again = pr_242(answers=(answer,), reviews=(attempt(3, 2), attempt(5, 1)))
    assert review_run.stop(again.landing or Landing()) == review_run.Stop(
        round=4, counts=(11, 9, 2, 1)
    )
    hold = held(again).task.hold
    assert isinstance(hold, Blocked)
    assert (
        "at round 4, after 4 rounds in a row with a must-fix: 11, 9, 2, 1" in hold.why
    )
    clean = pr_242(answers=(answer,), reviews=(attempt(3, 2), attempt(5, 0)))
    assert review_run.stop(clean.landing or Landing()) is None


def test_a_start_over_keeps_the_owners_answers() -> None:
    from lem.model.task import ending

    answer = StopAnswer(round=3, answer="repair", at=at(4))
    over = ending.started_over(pr_242(answers=(answer,)), "a new base")
    assert (over.landing or Landing()).answers == (answer,)
    assert [one.number for one in review_run.numbered(over.landing or Landing())] == [
        1,
        2,
        3,
    ]


# ---- the stop in every landing ----


def test_criterion_4_the_stop_holds_with_his_standing_merge_and_in_a_task_that_goes_alone() -> (
    None
):
    reviews = (attempt(1, 11), attempt(2, 9), attempt(3, 2))
    record = task(**{**PREPARED, "filed": (), "reviews": reviews, "standing": STANDING})
    alone = replace(record, task=replace(record.task, mode="alone"))
    assert phases.due(held(alone), world()).why == f"{WHY}; {FIX}"
    assert phases.due(alone, world()).step == "stop"


def test_criterion_11_an_open_request_whose_third_round_the_release_before_proposed_stops() -> (
    None
):
    reviews = (attempt(1, 11), attempt(2, 9), attempt(3, 2))
    record = task("open", **{**OPENED, "reviews": reviews, "standing": STANDING})
    found = phases.due(record, world(pull=SEEN))
    assert found.step == "stop"
    assert following.following(SLUG, found).command == f"lem land stop {SLUG}"
    assert phases.due(held(record), world(pull=SEEN)).why == f"{WHY}; {FIX}"
    assert owner_due.due_of(Look(record=record)) == found
    without = task("open", **{**OPENED, "reviews": reviews[:2]})
    assert phases.due(without, world(pull=SEEN)).step != "stop"


@pytest.mark.parametrize(
    "status", ["landing", "queued", "shaping", "building", "planned"]
)
def test_a_move_that_cleared_the_hold_leaves_the_stop_and_next_names_lem_land_stop(
    status: Status,
) -> None:
    record = pr_242()
    cleared = replace(record, task=replace(record.task, status=status))
    found = phases.due(cleared, world())
    assert found.step == "stop"
    assert found.why == f"{WHY}, and its hold is not on the task: it goes back"
    assert following.following(SLUG, found).command == f"lem land stop {SLUG}"


def test_another_hold_first_names_its_own_way_on_and_never_lem_land_stop() -> None:
    seat = Blocked(
        why="the seat codex failed: the model is not on this machine",
        fix=f"lem seat again {SLUG} once the owner has fixed it",
        seat="codex",
        since=MOMENT,
    )
    other = f"{WHY}, after another hold of the task: {seat.why}; {seat.fix}"
    preparing = replace(pr_242(), task=replace(pr_242().task, hold=seat))
    assert phases.due(preparing, world()) == Due(step="wait", why=other)
    reviews = (attempt(1, 11), attempt(2, 9), attempt(3, 2))
    opened = task("open", **{**OPENED, "reviews": reviews})
    opened = replace(opened, task=replace(opened.task, hold=seat))
    assert phases.due(opened, world(pull=SEEN)) == Due(step="wait", why=other)
    parked = replace(pr_242(), task=replace(pr_242().task, hold=Parked(since=MOMENT)))
    found = phases.due(parked, world())
    assert found.step == "wait"
    assert found.why.endswith(f"lem task resume {SLUG} brings it back on his word")
    breaker = BreakerHold(number=1, since=MOMENT)
    broken = replace(pr_242(), task=replace(pr_242().task, hold=breaker))
    found = phases.due(broken, world())
    assert found.step == "wait"
    assert found.why.endswith(f"lem waiting names the way on of {SLUG}'s hold")


def test_the_board_and_the_list_of_waits_show_the_stop_as_the_owners_block() -> None:
    stopped = held(pr_242())
    rows = blocked_rows(Look(record=stopped))
    assert [(row.kind, row.task, row.since) for row in rows] == [
        ("blocked", SLUG, at(3))
    ]


# ---- the hold refuses every move but a drop ----


@pytest.mark.parametrize(
    ("status", "start_over"),
    [
        ("planned", None),
        ("ready", "a new base"),
        ("shaping", None),
        ("ready", None),
    ],
)
def test_the_stops_hold_refuses_every_move_but_a_drop(
    status: Status, start_over: str | None
) -> None:
    stopped = held(pr_242()).task
    refused = table.refusal(stopped, status, start_over)
    assert refused is not None
    assert (refused.code, refused.why, refused.fix) == (
        "review-stop",
        f"{SLUG} waits for the owner: {WHY}, and only his answer lifts that stop",
        f"{FIX}; a drop ends it",
    )
    assert table.refusal(stopped, "dropped", None) is None


@pytest.mark.parametrize(
    ("status", "start_over"),
    [("planned", None), ("ready", "a new base"), ("shaping", None)],
)
def test_the_stop_with_no_hold_after_an_update_refuses_every_move_but_a_drop(
    tmp_path: Path, status: Status, start_over: str | None
) -> None:
    where = workspace(tmp_path / "repo")
    tasks.create(where.state, pr_242())
    with pytest.raises(Refusal) as error:
        move.moved(where.checkout, SLUG, status, (), start_over)
    assert (error.value.code, error.value.why, error.value.fix) == (
        "review-stop",
        f"{SLUG} waits for the owner: {WHY}, and only his answer lifts that stop",
        UNHELD_FIX,
    )
    with pytest.raises(Refusal) as planning:
        planned.planned(where, SLUG, Plan(path="", tasks=1))
    assert planning.value.code == "review-stop"
    assert tasks.read(where.state, SLUG).task.status == "landing"
    dropped = move_write.moved(pr_242(), status="dropped", line="dropped", now=at(5))
    assert dropped.task.status == "dropped"


def test_the_stop_with_no_hold_on_a_planned_task_refuses_its_build(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "repo")
    record = pr_242()
    tasks.create(
        where.state, replace(record, task=replace(record.task, status="planned"))
    )
    with pytest.raises(Refusal) as error:
        building.started(where, SLUG)
    assert (error.value.code, error.value.why, error.value.fix) == (
        "review-stop",
        f"{SLUG} waits for the owner: {WHY}, and only his answer lifts that stop",
        UNHELD_FIX,
    )
    assert tasks.read(where.state, SLUG).task.status == "planned"


def queued(where: Workspace) -> None:
    """Create the task of PR 242 that moves of the release before took to queued after its
    third round, with no hold and nothing it waits behind."""
    record = pr_242()
    tasks.create(
        where.state, replace(record, task=replace(record.task, status="queued"))
    )


@pytest.mark.parametrize("status", ["building", "shaping"])
def test_the_stop_with_no_hold_on_a_queued_task_refuses_its_move_out_of_the_queue(
    tmp_path: Path, status: Status
) -> None:
    where = workspace(tmp_path / "repo")
    queued(where)
    with pytest.raises(Refusal) as error:
        move.moved(where.checkout, SLUG, status, ())
    assert (error.value.code, error.value.why, error.value.fix) == (
        "review-stop",
        f"{SLUG} waits for the owner: {WHY}, and only his answer lifts that stop",
        UNHELD_FIX,
    )
    assert tasks.read(where.state, SLUG).task.status == "queued"


def test_the_stop_with_no_hold_on_a_queued_task_refuses_the_owners_start(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "repo")
    queued(where)
    with pytest.raises(Refusal) as error:
        start.start(where.checkout, SLUG, f"start {SLUG} now")
    assert (error.value.code, error.value.why, error.value.fix) == (
        "review-stop",
        f"{SLUG} waits for the owner: {WHY}, and only his answer lifts that stop",
        UNHELD_FIX,
    )
    assert tasks.read(where.state, SLUG).task.status == "queued"


@pytest.mark.parametrize("status", ["queued", "planned", "shaping", "ready"])
def test_every_move_into_a_build_meets_the_stop_with_no_hold_in_the_one_write(
    status: Status,
) -> None:
    # the one place of the check: the write of `lem task move`, of his word that starts a
    # queued task and of `lem task build`, whatever its caller checked before
    record = pr_242()
    stopped = replace(record, task=replace(record.task, status=status))
    with pytest.raises(Refusal) as error:
        move_write.moved(stopped, status="building", line="build", now=at(5))
    assert (error.value.code, error.value.why, error.value.fix) == (
        "review-stop",
        f"{SLUG} waits for the owner: {WHY}, and only his answer lifts that stop",
        UNHELD_FIX,
    )


def test_a_planned_task_under_the_stop_with_no_hold_takes_its_hold_and_his_answer(
    tmp_path: Path,
) -> None:
    # a move of the release before took the task to planned after its third round
    where = workspace(tmp_path / "repo")
    record = pr_242()
    planned_task = replace(record, task=replace(record.task, status="planned"))
    tasks.create(where.state, planned_task)
    found = phases.settled(planned_task)
    assert found == Due(
        step="stop", why=f"{WHY}, and its hold is not on the task: it goes back"
    )
    assert following.following(SLUG, found).command == f"lem land stop {SLUG}"
    assert owner_due.due_of(Look(record=planned_task)) == found
    review_stop.run(where.checkout, SLUG, LINK)
    stopped = tasks.read(where.state, SLUG)
    assert stopped.task.status == "planned"
    assert [(row.kind, row.task) for row in blocked_rows(Look(record=stopped))] == [
        ("blocked", SLUG)
    ]
    assert owner_due.due_of(Look(record=stopped)) == Due(
        step="wait", why=f"{WHY}; {FIX}"
    )
    stop_answer.run(where.checkout, SLUG, (3, "repair"), hear=heard)
    after = tasks.read(where.state, SLUG)
    assert after.task.hold is None
    assert phases.settled(after) == Due(
        step="none", why="the task is planned: it lands once it is ready"
    )
    assert building.refusal(after, where) is None


def planned_waiting(where: Workspace) -> OwnerHold:
    """Create the task of PR 242 that a move of the release before took to planned after its
    third round, with the owner's wait for his read of its plan; return that wait."""
    record = pr_242()
    plan = Plan(path="docs/plans/fix-the-login.md", tasks=1)
    planned_task = replace(
        record, task=replace(record.task, status="planned", plan=plan)
    )
    waiting = plan_read.waiting(planned_task, now=at(4), explainer="plan-1.html")
    tasks.create(where.state, waiting)
    hold = waiting.task.hold
    assert isinstance(hold, OwnerHold)
    return hold


def test_the_plans_wait_with_the_stop_refuses_the_build_and_gives_way_to_the_stops_hold(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "repo")
    wait = planned_waiting(where)
    with pytest.raises(Refusal) as error:
        building.started(where, SLUG)
    assert (error.value.code, error.value.why, error.value.fix) == (
        "review-stop",
        f"{SLUG} waits for the owner: {WHY}, and only his answer lifts that stop",
        UNHELD_FIX,
    )
    with pytest.raises(Refusal) as moving:
        move.moved(where.checkout, SLUG, "building", ())
    assert moving.value.code == "review-stop"
    waiting = tasks.read(where.state, SLUG)
    assert (waiting.task.status, waiting.task.hold) == ("planned", wait)
    found = phases.settled(waiting)
    assert found == Due(
        step="stop", why=f"{WHY}, and its hold is not on the task: it goes back"
    )
    review_stop.run(where.checkout, SLUG, LINK)
    stopped = tasks.read(where.state, SLUG)
    assert isinstance(stopped.task.hold, Blocked)
    assert (stopped.task.hold.why, stopped.task.hold.fix) == (WHY, FIX)
    stop_answer.run(where.checkout, SLUG, (3, "repair"), hear=heard)
    assert building.refusal(tasks.read(where.state, SLUG), where) is None


def test_his_answer_to_the_stop_keeps_the_plans_wait_for_his_build(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "repo")
    wait = planned_waiting(where)
    stop_answer.run(where.checkout, SLUG, (3, "repair"), hear=heard)
    answered = tasks.read(where.state, SLUG)
    assert (answered.task.status, answered.task.hold) == ("planned", wait)
    assert building.refusal(answered, where) is None


def test_a_hold_that_comes_first_with_the_stop_refuses_every_move_but_its_own_way_on(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "repo")
    record = pr_242()
    breaker = BreakerHold(number=1, since=MOMENT)
    planned_task = replace(
        record, task=replace(record.task, status="planned", hold=breaker)
    )
    tasks.create(where.state, planned_task)
    with pytest.raises(Refusal) as error:
        building.started(where, SLUG)
    assert (error.value.code, error.value.fix) == (
        "review-stop",
        f"lem land next {SLUG} names the way on of the hold that comes first; a drop ends it",
    )
    assert tasks.read(where.state, SLUG).task.status == "planned"
    fix = red_base.way_on(SLUG, "fix-base")
    red = Blocked(why=red_base.WHY, fix=fix, after="fix-base", since=MOMENT)
    blocked = replace(record, task=replace(record.task, status="ready", hold=red))
    with pytest.raises(Refusal) as building_past:
        move_write.moved(blocked, status="building", line="build", now=at(5))
    assert building_past.value.code == "review-stop"
    lifted = move_write.moved(
        blocked, status="ready", line="the base is green", now=at(5)
    )
    assert (lifted.task.status, lifted.task.hold) == ("ready", None)


def test_another_hold_with_the_stop_keeps_its_own_way_on() -> None:
    seat = Blocked(why="the seat codex failed", fix="go on", seat="codex", since=MOMENT)
    other = replace(pr_242(), task=replace(pr_242().task, hold=seat))
    assert table.unheld_stop(other, "ready") is None


def test_a_hold_of_another_kind_is_not_the_stops() -> None:
    blocked = Blocked(why="the base is red", fix="wait", after="fix-base", since=MOMENT)
    other = replace(pr_242().task, hold=blocked)
    assert stop_hold.waiting(other) is None
    assert table.refusal(other, "planned", None) is None


def test_a_hold_of_an_older_round_is_replaced_by_the_round_that_stops_now() -> None:
    answer = StopAnswer(round=3, answer="repair", at=at(4))
    old = held(pr_242())
    later = replace(
        old,
        landing=replace(
            old.landing or Landing(),
            answers=(answer,),
            reviews=(attempt(3, 2), attempt(5, 1)),
        ),
    )
    assert phases.due(later, world()).step == "stop"
    moved = stop_hold.blocked(later, at(5))
    assert isinstance(moved.task.hold, Blocked)
    assert "at round 4," in moved.task.hold.why
    assert phases.due(moved, world()).step == "wait"


# ---- lem land stop ----


def test_lem_land_stop_puts_a_cleared_hold_back_with_its_one_line(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "repo")
    tasks.create(where.state, pr_242())
    said = review_stop.run(where.checkout, SLUG, LINK)
    hold = tasks.read(where.state, SLUG).task.hold
    assert isinstance(hold, Blocked)
    assert (hold.why, hold.fix) == (WHY, FIX)
    assert said.say == (
        f"The landing of {SLUG} waits for the owner: {WHY}. Answer in the Inbox ({LINK}), "
        "or type your answer here."
    )
    again = review_stop.run(where.checkout, SLUG, LINK)
    assert tasks.read(where.state, SLUG).task.hold == hold
    assert again.say == said.say


@pytest.mark.parametrize(
    "record",
    [
        pr_242(reviews=(attempt(3, 0),)),
        pr_242(answers=(StopAnswer(round=3, answer="merge", at=at(4)),)),
    ],
)
def test_lem_land_stop_refuses_when_the_rule_does_not_stop_the_task(
    tmp_path: Path, record: Record
) -> None:
    where = workspace(tmp_path / "repo")
    tasks.create(where.state, record)
    with pytest.raises(Refusal) as error:
        review_stop.run(where.checkout, SLUG, LINK)
    assert error.value.code == "no-stop"
    assert tasks.read(where.state, SLUG).task.hold is None


def test_lem_land_stop_leaves_another_hold_first(tmp_path: Path) -> None:
    where = workspace(tmp_path / "repo")
    parked = replace(pr_242(), task=replace(pr_242().task, hold=Parked(since=MOMENT)))
    tasks.create(where.state, parked)
    with pytest.raises(Refusal) as error:
        review_stop.run(where.checkout, SLUG, LINK)
    assert error.value.code == "held"
    assert tasks.read(where.state, SLUG).task.hold == Parked(since=MOMENT)


def test_lem_land_stop_refuses_a_task_that_ended(tmp_path: Path) -> None:
    where = workspace(tmp_path / "repo")
    tasks.create(
        where.state, replace(pr_242(), task=replace(pr_242().task, status="dropped"))
    )
    with pytest.raises(Refusal) as error:
        review_stop.run(where.checkout, SLUG, LINK)
    assert error.value.code == "not-due"


# ---- across an update ----


class LandingBefore(Frozen, frozen=True, kw_only=True):
    """The keys of `Landing` that the release before reads, for the case: the reviews, the
    archived reviews and the round, each as this release writes it."""

    round: int = 1
    pushed: Sha | None = None
    reviews: tuple[Reviewed, ...] = ()
    archived: tuple[Reviewed, ...] = ()


def test_criterion_11_the_release_before_reads_past_the_answers_and_finds_each_old_key() -> (
    None
):
    answer = StopAnswer(round=3, answer="repair", at=at(4))
    made = pr_242(answers=(answer,)).landing or Landing()
    written = msgspec.json.encode(made)
    unanswered = msgspec.json.encode(replace(made, answers=()))
    new = msgspec.json.decode(written, type=dict[str, object])
    old = msgspec.json.decode(unanswered, type=dict[str, object])
    assert set(new) - set(old) == {"answers"}
    assert {key: new[key] for key in old} == old
    before = msgspec.json.decode(written, type=LandingBefore)
    assert before == msgspec.json.decode(unanswered, type=LandingBefore)
    assert [one.counts.must_fix for one in before.archived] == [11, 9]


def test_criterion_11_a_landing_the_release_before_wrote_keeps_its_count_of_rounds() -> (
    None
):
    written = msgspec.json.encode(pr_242().landing)
    # the release before wrote no answers, and its reviews have counts and no list
    assert b'"answers"' not in written
    assert b'"must"' not in written
    read = msgspec.json.decode(written, type=Landing)
    assert read.answers == ()
    assert review_run.stop(read) == review_run.Stop(round=3, counts=(11, 9, 2))


def test_criterion_11_the_stops_hold_is_a_hold_the_release_before_reads() -> None:
    hold = held(pr_242()).task.hold
    written = msgspec.json.encode(hold)
    assert msgspec.json.decode(written, type=dict[str, object]) == {
        "kind": "blocked",
        "why": WHY,
        "fix": FIX,
        "since": msgspec.json.decode(msgspec.json.encode(at(3))),
    }
    assert msgspec.json.decode(written, type=Blocked) == hold
