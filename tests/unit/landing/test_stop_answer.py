"""The owner's answers "repair once more" and "drop" to the stop after review rounds that keep
leaving a must-fix (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 4; criteria 6
and 9): `lem land answer SLUG --round N repair|merge|drop` keeps a repair against its round and
lifts the hold, and the landing names the fix and one more round past the limit of two rounds in
a landing; a drop drops the task as `lem task move SLUG dropped` does, with its pull request left
open; an answer for another round, with no stop, or behind another hold is refused, and writes
nothing. The answer "merge" is `tests/unit/landing/test_stop_merge.py`'s."""

from contextlib import contextmanager
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.owner_turns import SAID, heard
from fakes.ports import fake_ports
from lem.app.landing import stop_answer
from lem.kernel.errors import Refusal
from lem.model.landing import (
    begin,
    green_review,
    phases,
    review,
    review_due,
    review_run,
    start,
)
from lem.model.landing import stop_answer as answer_rule
from lem.model.landing.world import Due, Held
from lem.ports.forge_facts import Pull
from lem.records.holds import Blocked, Parked
from lem.records.journal.task import StateNoted
from lem.records.landing.record import Landing, StopAnswer
from lem.store import steps, tasks
from unit.landing.test_review_stop import (
    SLUG,
    at,
    attempt,
    held,
    pr_242,
)
from unit.landing.worlds import (
    BRANCH,
    CHECKED,
    MOMENT,
    OPENED,
    OTHER,
    PULL,
    TIP,
    task,
    world,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.store.places import Workspace

ROUND_4 = (
    "the review stopped the task at round 4, after 4 rounds in a row with a must-fix: "
    "11, 9, 2, 1"
)


def stored(tmp_path: Path, record: Record) -> Workspace:
    """A workspace that holds `record`."""
    where = workspace(tmp_path / "repo")
    tasks.create(where.state, record)
    return where


def answered(record: Record, number: int, minute: int) -> Record:
    """The record with the owner's repair of round `number` at `minute`."""
    return answer_rule.repaired(record, number, at(minute))


def with_reviews(record: Record, *reviews: object) -> Record:
    """The record with more review rounds in its landing."""
    landing = record.landing or Landing()
    return replace(
        record, landing=replace(landing, reviews=(*landing.reviews, *reviews))
    )


# ---- repair once more ----


def test_criterion_6_repair_keeps_the_answer_lifts_the_hold_and_names_the_fix(
    tmp_path: Path,
) -> None:
    where = stored(tmp_path, held(pr_242()))
    said = stop_answer.run(where.checkout, SLUG, (3, "repair"), hear=heard)
    after = tasks.read(where.state, SLUG)
    landing = after.landing or Landing()
    assert [(one.round, one.answer) for one in landing.answers] == [(3, "repair")]
    assert after.task.hold is None
    assert after.task.status == "landing"
    entry = after.journal[-1]
    assert isinstance(entry, StateNoted)
    assert entry.hold is None
    assert entry.line == (
        "the owner answered repair once more at round 3: one fix and one more round"
    )
    assert said.say == (
        "The owner answered repair once more at round 3. Start the fix of the open "
        "must-fix before the next review."
    )
    due = phases.due(after, world())
    assert (due.step, due.why) == (
        "review-fix",
        "the owner asked for the fix of review round 3 before another review",
    )


def test_criterion_6_repair_gives_one_more_round_past_the_limit_of_two_in_a_landing() -> (
    None
):
    # 11 and 9 before the start over; 2, then 1 after his first repair, in this landing
    first = answered(held(pr_242()), 3, 4)
    fourth = with_reviews(first, attempt(5, 1))
    assert review_run.stop(fourth.landing or Landing()) == review_run.Stop(
        round=4, counts=(11, 9, 2, 1)
    )
    stopped = held(fourth)
    assert isinstance(stopped.task.hold, Blocked)
    assert stopped.task.hold.why == ROUND_4
    assert phases.due(stopped, world()).step == "wait"
    # two rounds of this landing are on record: his answer gives the fix one more
    again = answered(stopped, 4, 6)
    assert len(review_due.rounds(again.landing or Landing())) == 2
    assert review_due.counted(again.landing or Landing()) == ()
    due = phases.due(again, world())
    assert (due.step, due.why) == (
        "review-fix",
        "the owner asked for the fix of review round 4 before another review",
    )
    # that round leaves none: the run ends and the landing goes on
    clean = with_reviews(again, replace(attempt(7, 0), kind="round"))
    assert review_run.stop(clean.landing or Landing()) is None
    assert isinstance(review.holds(clean, world()), Held)
    assert phases.due(clean, world()).step not in {"read", "wait", "stop"}


def test_criterion_6_a_must_fix_in_the_round_after_repair_stops_the_task_again() -> (
    None
):
    first = answered(held(pr_242()), 3, 4)
    fourth = with_reviews(first, attempt(5, 1))
    stopped = held(fourth)
    due = phases.due(stopped, world())
    assert due.step == "wait"
    assert due.why.startswith(f"{ROUND_4}; ")
    assert f"lem land answer {SLUG} --round 4 repair|merge|drop" in due.why


def test_the_review_reasons_count_the_rounds_after_his_repair() -> None:
    first = answered(held(pr_242()), 3, 4)
    again = answered(held(with_reviews(first, attempt(5, 1))), 4, 6)
    later = with_reviews(again, attempt(7, 2))
    reasons = green_review.fixes(
        later.landing or Landing(), attempt(7, 2), worded=False
    )
    assert [reason.text for reason in reasons] == ["the review left 2 must-fix"]


def test_design_choice_7_a_reviewer_silent_twice_after_repair_sends_it_on_not_reviewed() -> (
    None
):
    again = answered(
        held(with_reviews(answered(held(pr_242()), 3, 4), attempt(5, 1))), 4, 6
    )
    repaired = replace(
        again,
        landing=replace(
            again.landing or Landing(), checked=replace(CHECKED, tip=OTHER, tree=OTHER)
        ),
    )
    silent = with_reviews(
        repaired,
        replace(attempt(7, None), tip=OTHER),
        replace(attempt(8, None), tip=OTHER),
    )
    seen = world(tip=OTHER, tree=OTHER)
    found = review.holds(silent, seen)
    assert (
        found.why
        == "not reviewed: two attempts in a row, and no source answered: the review of the change"
    )
    assert phases.due(silent, seen).step == "file"


def test_a_gap_round_after_his_repair_still_counts_from_the_newer_of_the_two() -> None:
    from lem.records.landing.propose import GapRound

    first = answered(held(pr_242()), 3, 4)
    landing = first.landing or Landing()
    late_gap = replace(landing, gap_round=GapRound(tip=TIP, gap="a gap", at=at(10)))
    later = replace(late_gap, reviews=(*landing.reviews, attempt(9, 1), attempt(11, 0)))
    assert [one.attempt for one in review_due.counted(later)] == [11]
    early_gap = replace(later, gap_round=GapRound(tip=TIP, gap="a gap", at=at(2)))
    assert [one.attempt for one in review_due.counted(early_gap)] == [9, 11]


def test_an_open_request_the_release_before_proposed_gets_a_new_round_after_repair() -> (
    None
):
    reviews = (attempt(1, 11), attempt(2, 9), attempt(3, 2))
    record = task("open", **{**OPENED, "reviews": reviews})
    assert phases.due(record, world()).step == "stop"
    after = answered(held(record), 3, 4)
    due = phases.due(after, world())
    why = (
        "the owner answered repair once more at round 3: a new round for the fix of its "
        "must-fix"
    )
    assert (due.step, due.why) == ("start", why)
    started = start.decide(after, world(), start.Facts(), conflicting=False)
    assert not isinstance(started, Refusal)
    new_round = begin.begun(after, started, world())
    due = phases.due(new_round, world())
    assert (due.step, due.why) == (
        "review-fix",
        "the owner asked for the fix of review round 3 before another review",
    )
    # a proposal after his answer is the proposal of the round he asked for
    proposed = replace(
        after,
        landing=replace(
            after.landing or Landing(),
            proposed=replace(OPENED["proposed"], at=at(9)),
            reviews=(*reviews, attempt(8, 0)),
        ),
    )
    assert phases.due(proposed, world()).step != "start"


# ---- drop ----


def test_criterion_9_drop_drops_the_task_and_leaves_its_pull_request_open(
    tmp_path: Path,
) -> None:
    reviews = (attempt(1, 11), attempt(2, 9), attempt(3, 2))
    record = held(task("open", **{**OPENED, "reviews": reviews}))
    where = stored(tmp_path, record)
    shown = Pull(
        number=PULL.number,
        url=PULL.url,
        title=PULL.title,
        state="open",
        head=TIP,
        head_ref=BRANCH,
        base="main",
    )
    git = ModelGit(checkout=where.checkout)
    forge = LocalForge(remote=git, pulls={PULL.number: shown})
    said = stop_answer.run(
        where.checkout, SLUG, (3, "drop"), fake_ports(git, forge), hear=heard
    )
    after = tasks.read(where.state, SLUG)
    assert after.task.status == "dropped"
    assert after.task.hold is None
    assert forge.pulls[PULL.number].state == "open"
    assert msgspec.json.decode(said.outcome or b"{}") == {
        "slug": SLUG,
        "was": "open",
        "status": "dropped",
    }
    assert said.say == (
        f"{SLUG} is dropped on the owner's answer at round 3: its pull request {PULL.url} "
        "stays open for the owner to close."
    )
    entry = after.journal[-1]
    assert isinstance(entry, StateNoted)
    # the drop's line names his word for it (criterion 9 of
    # docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md)
    line = entry.line or ""
    assert line.startswith("the owner dropped it at the stop after review round 3: ")
    assert f'"{SAID}"' in line, line


def test_criterion_9_drop_of_a_task_with_no_pull_request_says_so(
    tmp_path: Path,
) -> None:
    where = stored(tmp_path, held(pr_242()))
    said = stop_answer.run(where.checkout, SLUG, (3, "drop"), hear=heard)
    assert tasks.read(where.state, SLUG).task.status == "dropped"
    assert said.say == (
        f"{SLUG} is dropped on the owner's answer at round 3: it has no pull request, and "
        "its branch keeps its commits."
    )


# ---- what is refused ----


@pytest.mark.parametrize(
    ("part", "expected"),
    [(None, "no-stop"), ("first-part", "no-stop"), ("first-part", "stale")],
)
def test_drop_checks_the_round_again_after_it_waits_for_the_step_lock(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    part: str | None,
    expected: str,
) -> None:
    stopped = held(pr_242())
    if part is not None:
        stopped = replace(stopped, task=replace(stopped.task, after=(part,)))
    where = stored(tmp_path, stopped)
    if part is not None:
        planned = task("planned")
        tasks.create(
            where.state,
            replace(planned, task=replace(planned.task, slug=part, part_of=SLUG)),
        )
    waited = steps.waited
    winner = (
        answer_rule.merged(stopped, 3, at(4), TIP)
        if expected == "no-stop"
        else held(with_reviews(answered(stopped, 3, 4), attempt(5, 1)))
    )

    @contextmanager
    def after_answer(state: Path, slug: str, step: str, now: Moment) -> Iterator[None]:
        if slug == SLUG:
            with steps.step(state, slug, stop_answer.STEP, at(4)):
                before = tasks.read(state, slug)
                tasks.update(state, slug, lambda _: winner, before.revision)
        with waited(state, slug, step, now):
            yield

    monkeypatch.setattr(steps, "waited", after_answer)
    with pytest.raises(Refusal) as error:
        stop_answer.run(where.checkout, SLUG, (3, "drop"), hear=heard)

    assert error.value.code == expected
    after = tasks.read(where.state, SLUG)
    assert replace(after, revision=winner.revision) == winner
    if part is not None:
        assert tasks.read(where.state, part).task.status == "planned"


def test_an_answer_to_an_older_round_is_stale_and_answers_nothing(
    tmp_path: Path,
) -> None:
    fourth = held(with_reviews(answered(held(pr_242()), 3, 4), attempt(5, 1)))
    where = stored(tmp_path, fourth)
    for word in ("repair", "drop", "merge"):
        with pytest.raises(Refusal) as error:
            stop_answer.run(where.checkout, SLUG, (3, word), hear=heard)
        assert error.value.code == "stale"
        assert error.value.why == (
            f"the answer names round 3, and the stop of {SLUG} waits on round 4: an "
            "answer to another round answers nothing"
        )
        assert f"lem land answer {SLUG} --round 4 repair|merge|drop" in error.value.fix
    after = tasks.read(where.state, SLUG)
    assert after.task.hold == fourth.task.hold
    assert after.task.status == "landing"
    assert len((after.landing or Landing()).answers) == 1


@pytest.mark.parametrize(
    "record",
    [
        pr_242(reviews=(attempt(3, 0),)),
        answered(held(pr_242()), 3, 4),
    ],
)
def test_any_answer_while_no_stop_holds_is_refused(
    tmp_path: Path, record: Record
) -> None:
    where = stored(tmp_path, record)
    for word in ("repair", "drop", "merge"):
        with pytest.raises(Refusal) as error:
            stop_answer.run(where.checkout, SLUG, (3, word), hear=heard)
        assert error.value.code == "no-stop"
    assert tasks.read(where.state, SLUG).task.status == "landing"
    landing = tasks.read(where.state, SLUG).landing or Landing()
    assert landing.answers == (record.landing or Landing()).answers


def test_an_answer_behind_another_hold_is_refused_but_a_drop(tmp_path: Path) -> None:
    parked = replace(pr_242(), task=replace(pr_242().task, hold=Parked(since=MOMENT)))
    where = stored(tmp_path, parked)
    with pytest.raises(Refusal) as error:
        stop_answer.run(where.checkout, SLUG, (3, "repair"), hear=heard)
    assert error.value.code == "held"
    assert tasks.read(where.state, SLUG).task.hold == Parked(since=MOMENT)
    # a drop passes another hold, as every drop of the owner does
    stop_answer.run(where.checkout, SLUG, (3, "drop"), hear=heard)
    assert tasks.read(where.state, SLUG).task.status == "dropped"


def test_an_answer_takes_a_planned_task_that_the_stop_holds_and_refuses_one_it_does_not(
    tmp_path: Path,
) -> None:
    # a move of the release before took the task to planned after its third round
    planned = replace(pr_242(), task=replace(pr_242().task, status="planned"))
    where = stored(tmp_path, planned)
    stop_answer.run(where.checkout, SLUG, (3, "drop"), hear=heard)
    assert tasks.read(where.state, SLUG).task.status == "dropped"
    clean = replace(planned, landing=replace(planned.landing or Landing(), reviews=()))
    other = stored(tmp_path / "other", clean)
    with pytest.raises(Refusal) as error:
        stop_answer.run(other.checkout, SLUG, (3, "repair"), hear=heard)
    assert error.value.code == "not-due"


def test_an_answer_to_a_task_that_ended_is_not_due(tmp_path: Path) -> None:
    ended = replace(pr_242(), task=replace(pr_242().task, status="dropped"))
    where = stored(tmp_path, ended)
    with pytest.raises(Refusal) as error:
        stop_answer.run(where.checkout, SLUG, (3, "drop"), hear=heard)
    assert error.value.code == "not-due"


def test_a_repair_with_the_hold_cleared_by_a_move_still_answers_the_rule(
    tmp_path: Path,
) -> None:
    where = stored(tmp_path, pr_242())
    stop_answer.run(where.checkout, SLUG, (3, "repair"), hear=heard)
    after = tasks.read(where.state, SLUG)
    assert (after.landing or Landing()).answers[-1].round == 3
    assert phases.due(after, world()).step == "review-fix"


def test_a_clean_rebase_of_an_archived_review_still_needs_its_fix(
    tmp_path: Path,
) -> None:
    from lem.app.landing import review_repair
    from lem.model.landing.review_fix import holds

    git = ModelGit.init(tmp_path, {"login.py": b"old"})
    base = git.fetched["main"]
    reviewed = git.store({"login.py": b"change"}, (base,), "fix: login")
    current_base = git.store(
        {"login.py": b"old", "new.py": b"base change"}, (base,), "fix: base"
    )
    rebased = git.store(
        {"login.py": b"change", "new.py": b"base change"}, (current_base,), "fix: login"
    )
    before = pr_242(reviews=(replace(attempt(3, 2), tip=reviewed),))
    after = answer_rule.repaired(before, 3, at(4))
    landing = after.landing or Landing()
    after = replace(
        after,
        landing=replace(
            landing, archived=(*landing.archived, *landing.reviews), reviews=()
        ),
    )
    seen = world(
        tip=rebased,
        tree=git.tree(tmp_path, rebased),
        base=current_base,
        base_in_tip=True,
    )
    proof = review_repair.gathered(git, tmp_path, after, seen)
    assert isinstance(holds(after, proof), Due)
    assert review_due.floor(after, ()).kind == "round"


def test_the_release_before_reads_past_a_repair_answer() -> None:
    from unit.landing.test_review_stop import LandingBefore

    made = answered(held(pr_242()), 3, 4).landing or Landing()
    before = msgspec.json.decode(msgspec.json.encode(made), type=LandingBefore)
    assert [one.counts.must_fix for one in before.archived] == [11, 9]
    assert made.answers == (StopAnswer(round=3, answer="repair", at=at(4)),)
