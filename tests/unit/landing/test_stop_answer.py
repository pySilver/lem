"""The owner's answers "repair once more" and "drop" to the stop after review rounds that keep
leaving a must-fix (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 4; criteria 6
and 9): `lem land answer SLUG --round N repair|merge|drop` keeps a repair against its round and
lifts the hold, and the landing names the fix and one more round past the limit of two rounds in
a landing; a drop drops the task as `lem task move SLUG dropped` does, with its pull request left
open, and a drop checks the round again after it waits for the step lock; an answer for another
round or with no stop is refused, and writes nothing. A fix builder of his Repair that ends
with no commit ends that Repair, so one answer starts one builder
(`docs/plans/2026-12-18-repairs-carry-their-fix.md`, criterion 5). The answer "merge" is
`tests/unit/landing/test_stop_merge.py`'s."""

from contextlib import contextmanager
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.owner_turns import SAID, heard
from fakes.ports import fake_ports
from lem.app.landing import owner_repair_end, review_repair, stop_answer
from lem.kernel.errors import Refusal
from lem.model.landing import (
    begin,
    phases,
    review,
    review_due,
    review_run,
    start,
)
from lem.model.landing import stop_answer as answer_rule
from lem.model.landing.world import Due, Held
from lem.ports.forge_facts import Pull
from lem.records.holds import Blocked
from lem.records.journal.task import StateNoted
from lem.records.landing.record import Landing, StopAnswer
from lem.records.work import Span
from lem.store import steps, tasks
from unit.landing.owner_repairs import NO_COMMIT, repair, repaired
from unit.landing.owner_word import seen_as
from unit.landing.test_review_stop import (
    SLUG,
    WHY,
    at,
    attempt,
    held,
    pr_242,
)
from unit.landing.worlds import (
    BRANCH,
    OPENED,
    OTHER,
    PROPOSED,
    PULL,
    TIP,
    task,
    world,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from lem.app.owner.word import Act
    from lem.records.base import Moment
    from lem.records.owner_word import OwnerWord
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


def merge_repaired(record: Record, *repairs: dict[str, object]) -> Record:
    """`record` proposed at `OTHER`, with his repairs `repairs` of that tip at the merge call;
    `record` as it is with none."""
    if not repairs:
        return record
    landing = replace(
        record.landing or Landing(), proposed=replace(PROPOSED, tip=OTHER)
    )
    return repaired(replace(record, landing=landing), *repairs)


# ---- repair once more ----


@pytest.mark.parametrize(
    "earlier",
    [
        pytest.param((), id="no-merge-repair"),
        pytest.param((repair(at(0), tip=OTHER, ended=at(1)),), id="merge-repair-ended"),
        pytest.param((repair(at(0), tip=OTHER),), id="merge-repair-committed"),
    ],
)
def test_criterion_6_repair_keeps_the_answer_lifts_the_hold_and_names_the_fix(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    earlier: tuple[dict[str, object], ...],
) -> None:
    """His Repair at the stop of round 3 starts its fix builder; when that builder commits
    nothing, `lem land repair --none` ends that Repair alone, also beside an earlier Repair at
    the merge call of the proposed tip (PR 422: its builder committed `OTHER`'s successor and
    left it unended), and the stop's question goes back to him."""
    where = stored(tmp_path, held(merge_repaired(pr_242(), *earlier)))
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
    # its fix builder ends with no commit: that ends his Repair, and the same answer starts
    # no second fix builder (decision 14 of `docs/plans/2026-12-18-repairs-carry-their-fix.md`)
    builder = Span(name="builder", job=review_repair.JOB, start=at(5), end=at(6))
    ended = tasks.update(
        where.state,
        SLUG,
        lambda one: replace(
            one, task=replace(one.task, spans=(*one.task.spans, builder))
        ),
        after.revision,
    )
    due = phases.due(ended, world())
    assert (due.step, f"lem land repair {SLUG} --none" in due.why) == ("wait", True), (
        due
    )
    assert review_repair.following(where.state, ended) is None
    seen_as(monkeypatch, lambda *_, **__: world())
    owner_repair_end.run(where.checkout, SLUG, NO_COMMIT)
    gone = tasks.read(where.state, SLUG)
    landing = gone.landing or Landing()
    assert [(one.answer, one.ended and one.ended.why) for one in landing.answers] == [
        ("repair", NO_COMMIT)
    ]
    assert landing.repairs == (ended.landing or Landing()).repairs
    due = phases.due(gone, world())
    assert (due.step, due.why.startswith(WHY)) == ("wait", True), due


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

# The other text of the owner's message with his drop: the task's record keeps it, and neither
# the board's line of the task nor the comment on its issue shows it.
HIDDEN = "Please also check the parking report."
# The journal's line of a drop as a release before this one wrote it: his whole message after
# the time of his word.
OLD_DROP = (
    f'the owner dropped it at the stop after review round 3: the owner typed "{SAID}" at '
    f'2026-12-17 09:12 UTC: "{SAID}. {HIDDEN}"'
)


def told_to_drop(act: Act) -> OwnerWord:
    """His typed word for the drop, `SAID`, from a message that goes on with `HIDDEN`."""
    return replace(heard(act), message=f"{SAID}. {HIDDEN}")


@pytest.mark.parametrize(
    "old",
    [
        pytest.param(False, id="a drop now"),
        pytest.param(True, id="the line of a drop a release before wrote"),
    ],
)
def test_criterion_9_drop_drops_the_task_and_leaves_its_pull_request_open(
    tmp_path: Path, *, old: bool
) -> None:
    """The drop's line on the board and the drop's comment on the issue quote his word and
    show none of the rest of his message, which the landing's record keeps with the answer
    `drop`; the comment cuts the line a release before wrote after the time of his word."""
    from lem.app.tasks.issues import words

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
        where.checkout, SLUG, (3, "drop"), fake_ports(git, forge), hear=told_to_drop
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
    if old:
        after = replace(after, journal=(*after.journal, replace(entry, line=OLD_DROP)))
        time = "2026-12-17 09:12 UTC"
    else:
        assert HIDDEN not in line, line
        landing = after.landing or Landing()
        (answered,) = [one for one in landing.answers if one.answer == "drop"]
        assert answered.round == 3
        assert answered.proof is not None
        assert answered.proof.message == f"{SAID}. {HIDDEN}"
        time = answered.proof.when()
        assert time in line, line
    comment = words.dropped(after)
    assert HIDDEN not in comment, comment
    assert f'"{SAID}"' in comment, comment
    assert time in comment, comment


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
