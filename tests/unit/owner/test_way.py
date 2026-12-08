"""The two facts of the way a task runs, read from its record (`model/owner/way.py`;
`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 1): `autonomous`, that it
runs without the owner now, which the merge rule of task 2 reads, and `from_start`, that it did
from its open. The module is new on this branch, so these cases name no criterion: the cases of
the criteria reach the same facts through names the base commit has too
(`tests/unit/owner/test_autonomous.py`, `tests/unit/task/test_auto_open.py`)."""

from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.records import record
from lem.app.tasks import open as opening
from lem.app.tasks.opening import Asked
from lem.model.owner import way
from lem.model.task import part_record, resumes
from lem.model.task.parts import Part
from lem.records.criteria import Criteria
from lem.records.task import Task
from unit.task.spaces import read, workspace

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "export-notes-in-order"
WORDS = "the export keeps the notes in their order"
OPEN = datetime(2026, 12, 6, 9, 0, tzinfo=UTC)
LATER = OPEN + timedelta(hours=2)
NIGHT = date(2026, 12, 6)


def task(**fields: object) -> Task:
    return record(SLUG, opened=OPEN, since=OPEN, **fields).task


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        ({}, (False, False)),
        ({"autonomous": True, "mode": "alone", "mode_since": OPEN}, (True, True)),
        ({"mode": "alone", "mode_since": LATER}, (True, False)),
        ({"mode": "with-owner", "mode_since": LATER}, (False, False)),
        ({"night": NIGHT, "mode": "alone", "mode_since": OPEN}, (True, True)),
        ({"night": NIGHT, "mode": "alone", "mode_since": LATER}, (True, False)),
        ({"night": NIGHT, "mode": "with-owner", "mode_since": LATER}, (False, False)),
    ],
    ids=[
        "a task opened with no key runs with him",
        "a task the key opened runs without him from its open",
        "a task he sent alone on 0.4.26 runs without him, not from its open",
        "a task he took back on 0.4.26 runs with him",
        "a night's task of 0.4.26 with the night's word runs without him from its open",
        "a night's task of 0.4.26 he sent alone again runs without him, not from its open",
        "a night's task of 0.4.26 he took back runs with him",
    ],
)
def test_whether_a_task_runs_without_the_owner_and_from_its_open(
    fields: dict[str, object], expected: tuple[bool, bool]
) -> None:
    found = task(**fields)
    assert (way.autonomous(found), way.from_start(found)) == expected


@pytest.mark.parametrize(
    "words",
    [{"auto": True}, {"night": "2026-12-07"}],
    ids=["the key", "a night"],
)
def test_a_task_the_key_or_a_night_opened_runs_without_the_owner_from_its_open(
    tmp_path: Path, words: dict[str, object]
) -> None:
    where = workspace(tmp_path)
    asked = msgspec.convert({"slug": SLUG, "ask": WORDS, **words}, Asked)
    opening.opened(where.checkout, asked)
    opened = read(where, SLUG).task
    assert way.autonomous(opened)
    assert way.from_start(opened)


def test_a_part_and_a_breakers_successor_keep_whether_it_ran_without_him_from_its_open() -> (
    None
):
    part = Part(slug=f"{SLUG}-1", ask="the first part", heading="The first part")
    keyed = task(autonomous=True, mode="alone", mode_since=OPEN)
    made = part_record.part_task(keyed, part, Criteria(), LATER)
    assert way.autonomous(made)
    assert way.from_start(made)
    went_alone = task(mode="alone", mode_since=LATER)
    old_part = part_record.part_task(went_alone, part, Criteria(), LATER)
    assert way.autonomous(old_part)
    assert not way.from_start(old_part)
    went_on = resumes.breaker_task(keyed, f"{SLUG}-2", 1, LATER)
    assert way.from_start(went_on)
    with_him = resumes.breaker_task(task(), f"{SLUG}-2", 1, LATER)
    assert not way.autonomous(with_him)


def test_a_task_lem_0_4_26_sent_alone_in_its_middle_did_not_run_without_him_from_its_open() -> (
    None
):
    old = {
        "slug": SLUG,
        "ask": WORDS,
        "opened": "2026-12-06T09:00:00Z",
        "status": "building",
        "since": "2026-12-06T11:00:00Z",
        "plan_only": True,
        "mode": "alone",
        "mode_since": "2026-12-06T10:00:00Z",
    }
    found = msgspec.json.decode(msgspec.json.encode(old), type=Task)
    assert (found.autonomous, way.autonomous(found), way.from_start(found)) == (
        False,
        True,
        False,
    )
