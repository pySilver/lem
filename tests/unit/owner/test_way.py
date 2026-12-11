"""The two facts of the way a task runs, read from its record (`model/owner/way.py`;
`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 1): `autonomous`, that it
runs without the owner now, which the merge rule of task 2 reads, and `from_start`, that it did
from its open. These cases name no criterion: the cases of the criteria reach the same facts
through older names (`tests/unit/task/test_auto_open.py`)."""

from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING

import pytest

from fakes.records import record
from lem.model.owner import way

if TYPE_CHECKING:
    from lem.records.task import Task


SLUG = "export-notes-in-order"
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
