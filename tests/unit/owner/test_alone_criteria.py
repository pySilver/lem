"""The criteria of a task that goes alone (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`,
criterion 2 and task 2): the night's path, with the personas' read of the very criteria approved,
no refusal for his own request or his No before, never his yes, never in his name, never a skip
of the read, and a pull request that says why it is not green; and a night's task that his first
word takes off the night's path (`docs/plans/2026-12-05-go-alone-review-fixes.md`, criterion 1),
also in its go-on after its breaker (`docs/plans/2026-12-05-go-alone-second-review-fixes.md`,
criterion 1)."""

import os
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.criteria import approve, persona, skipping
from lem.app.landing import pr_fast
from lem.app.tasks import goes_on, opening
from lem.cli.criteria import approve as approve_command
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.model.criteria import alone_approval, digest, reads, skip, waits
from lem.model.criteria.read import sheet_of
from lem.model.decisions import marks
from lem.model.landing import green_owner
from lem.model.owner import alone, turns
from lem.model.task import alone_word, merge_mark, release, resumes
from lem.records.approvals import Approval
from lem.records.busy import Busy
from lem.records.decisions import Taken
from lem.records.questions import Answer, Question
from lem.records.task import Shape
from lem.store import busy as busy_file
from lem.store import places, tasks
from unit.criteria import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
# Criterion 1 of `docs/plans/2026-12-05-go-alone-review-fixes.md`: the night opens
# tidy-export-names at 02:00; his "with me" at 08:00, his No at 08:30, his "go alone" at 09:00,
# on a day before the clock's, so that what a case writes now comes after each.
TIDY = "tidy-export-names"
NIGHT_OPEN = datetime(2026, 12, 4, 2, 0, tzinfo=UTC)
WITH_ME = NIGHT_OPEN + timedelta(hours=6)
SAID_NO = WITH_ME + timedelta(minutes=30)
GO_ALONE = NIGHT_OPEN + timedelta(hours=7)
# Criterion 1 of `docs/plans/2026-12-05-go-alone-second-review-fixes.md`: its breaker trips at
# 11:00, and it goes on in tidy-export-names-2 on the release before this one, which it began
# on; after its breaker, its criteria wait for him again at 11:30, and he says No at 11:45.
BREAKER_AT = NIGHT_OPEN + timedelta(hours=9)
WAIT_AGAIN = BREAKER_AT + timedelta(minutes=30)
NO_AGAIN = WAIT_AGAIN + timedelta(minutes=15)
GONE_ON = "tidy-export-names-2"
# The release before this one, from the place a release moves it, so that a release leaves
# this case green.
BEFORE = release.BEFORE
WORD = {"mode": "alone", "mode_since": world.EARLY}
OTHERS = Shape(type="feat", why="a ticket", track="full", someone_else=True)
HIS = Shape(type="feat", why="his words", track="full")
SMALL_HIS = Shape(type="docs", why="his words", track="small")


def home() -> Path:
    return paths.home(os.environ)


def busy() -> Busy:
    """His "busy" on the machine, said at eight."""
    said = msgspec.convert({"word": "busy", "at": EIGHT, "machine": "macbook"}, Busy)
    busy_file.said(home(), said)
    return said


def without_him(path: Path) -> approve.Asked:
    return approve.Asked(by="alone", path=path)


def refused(checkout: Path, asked: approve.Asked) -> Refusal:
    with pytest.raises(Refusal) as caught:
        approve.approved(checkout, world.SLUG, asked)
    return caught.value


def read_of(checkout: Path, path: Path, slug: str = world.SLUG) -> None:
    """The personas' read of the criteria of `path`, ended with two answers."""
    text = path.read_text(encoding="utf-8")
    found = sheet_of(text, path.name)
    marked = digest.of_texts(found.size, found.criteria)
    persona.noted(
        checkout,
        slug,
        ("done", "lem"),
        reads.Found(
            asked=2,
            answered=2,
            families=("opus",),
            criteria=len(found.criteria),
            flagged=0,
            digest=marked,
        ),
    )


def merge_whys(record: Record) -> list[str]:
    """The why of each merge mark of the owner's on record."""
    return [
        one.why
        for one in record.task.decisions
        if isinstance(one, Taken) and one.what == marks.REVIEW
    ]


def his_no() -> Question:
    said = Answer(option="no", label="No", source="board", at=world.EARLY)
    return Question(
        id="criterion:gift-note:20260101T090000Z",
        topic="criterion",
        question="Approve the criteria?",
        options=("yes", "no"),
        asked=world.EARLY,
        answer=said,
    )


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


# ---- criterion 2: the night's path, with the read of the very criteria ----


def test_his_own_request_that_goes_alone_is_approved_after_the_read_of_those_criteria(
    checkout: Path,
) -> None:
    world.task(checkout, hold=world.WAITS, shape=HIS, **WORD)
    path = world.sheet(checkout, world.FULL)
    assert refused(checkout, without_him(path)).code == "not-read"
    read_of(checkout, path)
    path.write_text(world.FULL.replace("1042", "1043"), encoding="utf-8")
    assert refused(checkout, without_him(path)).code == "not-read"
    path.write_text(world.FULL, encoding="utf-8")
    made = approve.approved(checkout, world.SLUG, without_him(path))
    task = world.read(checkout).task
    assert (made.by, made.size) == ("alone", "full")
    assert task.hold is None
    assert task.criteria.waited is None or task.criteria.waited.ended_by == 1
    assert task.owner_review is not None


def test_his_no_stays_as_he_gave_it_and_the_approval_without_him_ends_the_wait(
    checkout: Path,
) -> None:
    world.task(checkout, hold=world.WAITS, questions=(his_no(),), shape=HIS, **WORD)
    path = world.sheet(checkout, world.FULL)
    read_of(checkout, path)
    made = approve.approved(checkout, world.SLUG, without_him(path))
    task = world.read(checkout).task
    assert made.by == "alone"
    answers = [one.answer for one in task.questions if one.topic == "criterion"]
    assert [one.option for one in answers if one] == ["no"]
    assert task.hold is None


def test_the_fast_track_of_his_own_request_takes_the_read_and_never_his_name(
    checkout: Path,
) -> None:
    world.task(checkout, shape=SMALL_HIS, **WORD)
    path = world.sheet(checkout, world.SMALL)
    assert refused(checkout, approve.Asked(by="lem")).code == "goes-alone"
    read_of(checkout, path)
    made = approve.approved(checkout, world.SLUG, without_him(path))
    assert (made.by, made.size) == ("alone", "small")
    lines = pr_fast.approved_by(world.read(checkout))
    assert lines.endswith("without the owner (the task ran without the owner).")
    assert "someone else" not in lines
    assert pr_fast.UNREAD not in lines


def test_a_fast_track_of_the_day_that_goes_alone_grows_to_the_standard_track_after_a_read(
    checkout: Path,
) -> None:
    world.task(checkout, shape=SMALL_HIS, **WORD)
    small = world.sheet(checkout, world.SMALL)
    read_of(checkout, small)
    first = approve.approved(checkout, world.SLUG, without_him(small))
    assert (first.by, first.size) == ("alone", "small")
    grown = world.sheet(checkout, world.FULL)
    assert refused(checkout, without_him(grown)).code == "not-read"
    read_of(checkout, grown)
    made = approve.approved(checkout, world.SLUG, without_him(grown))
    assert (made.by, made.size, made.number) == ("alone", "full", first.number + 1)
    record = world.read(checkout)
    (reason,) = green_owner.approval(record.task)
    assert (reason.key.kind, reason.key.subject) == ("approved-alone", str(made.number))
    assert reason.text is not None
    assert reason.text.endswith(green_owner.ALONE)
    again = world.sheet(checkout, world.FULL.replace("1042", "1043"))
    read_of(checkout, again)
    assert refused(checkout, without_him(again)).code == "approved"


def test_busy_sends_his_own_request_alone_and_keeps_a_ticket_for_his_yes(
    checkout: Path,
) -> None:
    busy()
    world.task(checkout, hold=world.WAITS, shape=OTHERS)
    path = world.sheet(checkout, world.FULL)
    read_of(checkout, path)
    assert refused(checkout, without_him(path)).code == "not-his"
    assert world.read(checkout).task.criteria.approvals == ()
    world.task(checkout, slug="his-own", hold=world.WAITS, shape=HIS)
    mine = world.sheet(checkout, world.FULL, slug="his-own")
    found = sheet_of(mine.read_text(encoding="utf-8"), mine.name)
    persona.noted(
        checkout,
        "his-own",
        ("done", "lem"),
        reads.Found(
            asked=2,
            answered=2,
            families=("opus",),
            criteria=2,
            flagged=0,
            digest=digest.of_texts(found.size, found.criteria),
        ),
    )
    made = approve.approved(checkout, "his-own", without_him(mine))
    assert made.by == "alone"
    whys = merge_whys(world.read(checkout, "his-own"))
    assert whys == ["busy since 2026-12-05 08:00 UTC"]


def test_a_ticket_goes_alone_by_its_own_word_while_he_is_busy(checkout: Path) -> None:
    busy()
    world.task(checkout, hold=world.WAITS, shape=OTHERS, **WORD)
    path = world.sheet(checkout, world.FULL)
    read_of(checkout, path)
    made = approve.approved(checkout, world.SLUG, without_him(path))
    assert made.by == "alone"
    assert merge_whys(world.read(checkout)) == [merge_mark.GO_ALONE]


def test_an_approval_on_record_with_no_wait_refuses_and_a_task_with_him_refuses(
    checkout: Path,
) -> None:
    world.task(checkout, hold=world.WAITS, shape=HIS)
    path = world.sheet(checkout, world.FULL)
    assert refused(checkout, without_him(path)).code == "with-owner"
    approve.approved(checkout, world.SLUG, approve.Asked(by="owner", path=path))
    world.task(checkout, slug="went-later", shape=HIS, **WORD)
    stored = world.read(checkout)
    later = replace(stored.task, mode="alone", mode_since=EIGHT)
    found = alone_approval.of_the_day(
        later,
        sheet_of(world.FULL, "criteria.md"),
        None,
        alone.alone(later, None),
        grown=False,
    )
    assert found is not None
    assert found.code == "approved"


def test_a_nights_task_keeps_its_own_path(checkout: Path) -> None:
    world.task(checkout, night=EIGHT.date(), mode="alone")
    path = world.sheet(checkout, world.FULL)
    made = approve.approved(checkout, world.SLUG, without_him(path))
    assert made.by == "alone"
    assert world.read(checkout).task.owner_review is None


def nights_task(checkout: Path, *, sent_alone: bool) -> Record:
    """Criterion 1 of the review fixes, steps 1 to 4: the night opens tidy-export-names at
    02:00, as `lem task open --night` writes it; with `sent_alone`, his "with me" at 08:00 and
    his "go alone" at 09:00; his No to the criteria's wait at 08:30 either way."""
    asked = opening.Asked(
        slug=TIDY, ask="tidy the names of the export", night="2026-12-04"
    )
    made = opening.fresh(places.workspace(checkout), asked, None, NIGHT_OPEN)
    if sent_alone:
        with_me = alone_word.Word(said="with-me", at=WITH_ME)
        made, _ = alone_word.went(made, with_me, WITH_ME)
    waiting = waits.asked(made.task, WITH_ME, "the criteria wait for the owner", None)
    question = waits.question_of(waiting)
    assert question is not None
    no = Answer(option="no", label="No", source="board", at=SAID_NO)
    made = replace(made, task=waits.answered(waiting, question, no))
    if sent_alone:
        go_alone = alone_word.Word(said="alone", at=GO_ALONE)
        made, _ = alone_word.went(made, go_alone, GO_ALONE)
    return tasks.create(checkout / places.STATE, made)


def given_alone(path: Path, slug: str = TIDY) -> dict[str, object]:
    """The words of `lem criteria approve SLUG --file FILE --alone` as Click gives them to the
    command."""
    return {
        "slug": slug,
        "path": str(path),
        "small": False,
        "read": False,
        "alone": True,
        "shown": None,
        "question": None,
        "source": None,
    }


def test_go_alone_after_with_me_and_his_no_on_a_nights_task_approves_without_him(
    checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    nights_task(checkout, sent_alone=True)
    path = world.sheet(checkout, world.FULL, slug=TIDY)
    read_of(checkout, path, TIDY)
    given = given_alone(path)
    assert approve_command.wrong(given) is None
    monkeypatch.chdir(checkout)
    made = approve_command.run(msgspec.convert(given, approve_command.Call))
    assert isinstance(made, Approval)
    task = world.read(checkout, TIDY).task
    assert (made.by, task.criteria.approvals[-1].by) == ("alone", "alone")
    assert task.hold is None
    answers = [one.answer for one in task.questions if one.topic == "criterion"]
    assert [one.option for one in answers if one] == ["no"]


def test_go_alone_on_a_task_of_the_release_before_approves_its_go_on_after_its_breaker_without_him(
    checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    began = replace(nights_task(checkout, sent_alone=True), release=BEFORE)
    went = resumes.breaker_task(began.task, GONE_ON, 1, BREAKER_AT)
    waiting = waits.asked(went, WAIT_AGAIN, "the criteria wait for the owner", None)
    question = waits.question_of(waiting)
    assert question is not None
    no = Answer(option="no", label="No", source="board", at=NO_AGAIN)
    answered = waits.answered(waiting, question, no)
    tasks.create(checkout / places.STATE, goes_on.carried_record(began, answered))
    path = world.sheet(checkout, world.FULL, slug=GONE_ON)
    read_of(checkout, path, GONE_ON)
    given = given_alone(path, GONE_ON)
    monkeypatch.chdir(checkout)
    made = approve_command.run(msgspec.convert(given, approve_command.Call))
    assert isinstance(made, Approval)
    task = world.read(checkout, GONE_ON).task
    assert (made.by, task.criteria.approvals[-1].by) == ("alone", "alone")
    answers = [one.answer for one in task.questions if one.topic == "criterion"]
    assert [one.option for one in answers if one] == ["no", "no"]


def test_a_nights_task_with_no_word_since_its_open_keeps_the_nights_path(
    checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    nights_task(checkout, sent_alone=False)
    path = world.sheet(checkout, world.FULL, slug=TIDY)
    read_of(checkout, path, TIDY)
    task = world.read(checkout, TIDY).task
    assert alone.night_path(task) is True
    monkeypatch.chdir(checkout)
    with pytest.raises(Refusal) as caught:
        approve_command.run(msgspec.convert(given_alone(path), approve_command.Call))
    assert caught.value.code == "said-no"


def test_with_me_on_a_nights_task_takes_it_off_the_nights_path(checkout: Path) -> None:
    back = {"mode": "with-owner", "mode_since": world.EARLY}
    world.task(checkout, hold=world.WAITS, night=EIGHT.date(), **back)
    task = world.read(checkout).task
    assert alone.night_path(task) is False
    assert alone.alone(task, None).alone is False
    hold = turns.held(task)
    assert hold is not None
    assert turns.goes_on(task, hold, None) is False
    path = world.sheet(checkout, world.FULL)
    assert refused(checkout, without_him(path)).code == "not-his"


# ---- the personas' read is never skipped ----


def test_the_read_is_never_skipped_in_a_task_that_goes_alone(checkout: Path) -> None:
    world.task(checkout, hold=world.INTERVIEW, **WORD)
    with pytest.raises(Refusal) as caught:
        skipping.skipped(checkout, world.SLUG, "yes")
    assert caught.value.code == "skip-alone"


def test_go_alone_takes_back_a_skip_while_the_criteria_wait_and_not_after_his_yes() -> (
    None
):
    from fakes.records import record

    task = record("gift-note", status="shaping", hold=world.INTERVIEW).task
    skipped = skip.skipped(task, "yes", world.EARLY, None)
    word = alone_word.Word(said="alone", at=EIGHT)
    went, _ = alone_word.went(record("gift-note", **_fields(skipped)), word, EIGHT)
    assert went.task.criteria.skip == "no"
    yes = replace(
        skipped.criteria,
        approvals=(_approval(),),
        skip_approval=1,
    )
    approved = replace(skipped, criteria=yes, hold=None)
    kept, _ = alone_word.went(record("gift-note", **_fields(approved)), word, EIGHT)
    assert (kept.task.criteria.skip, kept.task.criteria.skip_approval) == ("yes", 1)


def _fields(task: object) -> dict[str, object]:
    return {
        field: getattr(task, field)
        for field in ("status", "hold", "criteria", "questions")
    }


def _approval() -> object:
    from lem.records.approvals import Approval

    return Approval(
        number=1,
        at=world.EARLY,
        by="owner",
        size="full",
        why="a word",
        digest="0" * 12,
        criteria=(),
    )


# ---- the waits of the shape go on without him ----


CASES = {
    "with him": ({}, None, world.WAITS, "his"),
    "his go alone: the criteria": (WORD, None, world.WAITS, "on"),
    "his go alone: the interview": (WORD, None, world.INTERVIEW, "on"),
    "busy: his own request": ({}, "busy", world.WAITS, "on"),
    "busy: a ticket's interview questions": (
        {"shape": OTHERS},
        "busy",
        world.INTERVIEW,
        "on",
    ),
    "busy: a ticket's criteria stay his": (
        {"shape": OTHERS},
        "busy",
        world.WAITS,
        "his",
    ),
    "busy and the ticket's own go alone": (
        {"shape": OTHERS, **WORD},
        "busy",
        world.WAITS,
        "on",
    ),
}


@pytest.mark.parametrize("case", list(CASES))
def test_the_waits_of_the_shape_go_on_without_him_when_the_task_goes_alone(
    case: str,
) -> None:
    from fakes.records import record

    fields, said, hold, whose = CASES[case]
    task = record("gift-note", status="shaping", hold=hold, **fields).task
    word = (
        None
        if said is None
        else msgspec.convert({"word": said, "at": EIGHT, "machine": "m"}, Busy)
    )
    goes_on = whose == "on"
    assert turns.goes_on(task, hold, word) is goes_on
    assert turns.his_turn(task, word) is not goes_on


# ---- the pull request ----


def test_the_pull_request_says_the_criteria_were_approved_while_it_ran_without_him(
    checkout: Path,
) -> None:
    world.task(checkout, hold=world.WAITS, shape=OTHERS, **WORD)
    path = world.sheet(checkout, world.FULL)
    read_of(checkout, path)
    approve.approved(checkout, world.SLUG, without_him(path))
    record = world.read(checkout)
    back = replace(record, task=replace(record.task, mode="with-owner"))
    for each in (record, back):
        (reason,) = green_owner.approval(each.task)
        assert reason.text is not None
        assert reason.text.endswith("while the task ran without the owner")


def test_the_fast_tracks_line_names_who_wrote_it_and_the_read_on_record(
    checkout: Path,
) -> None:
    world.task(checkout, shape=replace(OTHERS, track="small"), night=EIGHT.date())
    path = world.sheet(checkout, world.SMALL)
    approve.approved(checkout, world.SLUG, without_him(path))
    record: Record = world.read(checkout)
    line = pr_fast.approved_by(record)
    assert "(the night opened the task)" in line
    assert line.endswith(pr_fast.UNREAD)


def test_the_fast_tracks_line_of_a_ticket_his_go_alone_sent_says_it_ran_without_him(
    checkout: Path,
) -> None:
    world.task(checkout, shape=replace(OTHERS, track="small"), **WORD)
    path = world.sheet(checkout, world.SMALL)
    read_of(checkout, path)
    approve.approved(checkout, world.SLUG, without_him(path))
    line = pr_fast.approved_by(world.read(checkout))
    assert "(the task ran without the owner)" in line
    assert "someone else" not in line
    assert not line.endswith(pr_fast.UNREAD)


def test_the_fast_tracks_line_counts_no_read_of_other_text(checkout: Path) -> None:
    world.task(checkout, shape=replace(OTHERS, track="small"), night=EIGHT.date())
    read_of(checkout, world.sheet(checkout, world.SMALL.replace("receive", "accept")))
    path = world.sheet(checkout, world.SMALL)
    approve.approved(checkout, world.SLUG, without_him(path))
    assert pr_fast.approved_by(world.read(checkout)).endswith(pr_fast.UNREAD)
