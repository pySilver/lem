"""The line of the pull request's head "It ran without the owner from ..." holds for a task that
went alone at any time, from the moment it first did: by his "busy" alone, by his "go alone"
followed by his "with me", by its own word, or as a night's task; never for a task that did not,
also one whose merge he took by his own `/lem i-review` (criteria 3, 6 and 8 of
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`)."""

from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import record as fake_record
from lem.app.landing import pr_head
from lem.model.decisions import log, marks
from lem.model.task import alone_word, merge_mark, went_alone

if TYPE_CHECKING:
    from lem.records.record import Record

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
TEN = EIGHT + timedelta(hours=2)
NOON = EIGHT + timedelta(hours=4)
SLUG = "export-notes-in-order"


def building(**fields: object) -> Record:
    return fake_record(
        SLUG, status="building", opened=EIGHT - timedelta(hours=1), **fields
    )


def picked(record: Record, at: datetime) -> Record:
    asked = log.Logged(
        what="Keep an empty cell?", chose="Yes", why="the task goes alone", by="lem"
    )
    return log.logged(record, asked=asked, now=at)


def test_a_task_that_went_alone_only_by_busy_says_it_ran_without_him_from_the_busy() -> (
    None
):
    record = merge_mark.marked(building(), merge_mark.busy_why(EIGHT), EIGHT)
    record = picked(record, TEN)
    assert record.task.mode == "with-owner"
    assert pr_head.alone(record) == (
        "It ran without the owner from 2026-12-05 08:00 UTC.",
    )


def test_a_task_that_went_alone_and_then_with_him_says_it_from_its_go_alone() -> None:
    word = alone_word.Word(said=alone_word.ALONE, at=EIGHT)
    record, _ = alone_word.went(building(), word, EIGHT)
    back = alone_word.Word(said=alone_word.WITH_ME, at=NOON)
    record, _ = alone_word.went(record, back, NOON)
    assert (record.task.mode, record.task.mode_since) == ("with-owner", NOON)
    assert pr_head.alone(record) == (
        "It ran without the owner from 2026-12-05 08:00 UTC.",
    )


def test_a_second_go_alone_keeps_the_moment_of_the_first() -> None:
    first = alone_word.Word(said=alone_word.ALONE, at=EIGHT)
    record, _ = alone_word.went(building(), first, EIGHT)
    record, _ = alone_word.went(
        record, alone_word.Word(said=alone_word.WITH_ME, at=TEN), TEN
    )
    record, _ = alone_word.went(
        record, alone_word.Word(said=alone_word.ALONE, at=NOON), NOON
    )
    assert record.task.mode_since == NOON
    assert went_alone.since(record.task) == EIGHT


def test_a_task_that_never_went_alone_has_no_line_also_with_his_own_review_mark() -> (
    None
):
    asked = log.Logged(
        what=marks.REVIEW, chose=marks.REVIEWER, why="he reads this one", by="owner"
    )
    record = log.logged(building(), asked=asked, now=EIGHT)
    assert record.task.owner_review is not None
    assert pr_head.alone(record) == ()
    assert pr_head.alone(building()) == ()


def test_a_nights_task_says_it_from_its_open() -> None:
    record = building(mode="alone")
    record = replace(record, task=replace(record.task, night=EIGHT.date()))
    assert pr_head.alone(record) == (
        "It ran without the owner from 2026-12-05 07:00 UTC.",
    )
