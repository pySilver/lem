"""The one rule of whether a task goes alone now, read from the task's own word
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, "How it works", its second chart;
criteria 6 and 8; `docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 3), the night's path that his first word on a night's task
ends (`docs/plans/2026-12-05-go-alone-review-fixes.md`, criterion 1) and that a go-on of this
release keeps (`docs/plans/2026-12-05-go-alone-second-review-fixes.md`, criterion 1), and the
record forms its words keep: a record of Lem 0.4.23 or 0.4.24 reads, and what the new code writes
keeps each of its keys."""

from datetime import UTC, date, datetime, timedelta

import pytest
from msgspec.structs import replace

from fakes.records import record
from lem.model.owner import alone as rule
from lem.records.task import Shape, Task
from lem.records.tickets import Ticket

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
MINE = Shape(type="feat", why="his words", track="full")
THEIRS = replace(MINE, someone_else=True)
NIGHT = date(2026, 12, 5)


def task(**fields: object) -> Task:
    return record("export-notes-in-order", **fields).task


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        ({}, rule.Alone(alone=False)),
        ({"shape": THEIRS}, rule.Alone(alone=False)),
        ({"ticket": Ticket(tracker="github", id="44")}, rule.Alone(alone=False)),
        (
            {"mode": "alone", "mode_since": EIGHT, "shape": THEIRS, "plan_only": True},
            rule.Alone(alone=True, by="word", plan_only=True),
        ),
        ({"mode": "alone", "mode_since": EIGHT}, rule.Alone(alone=True, by="word")),
        (
            {"mode": "alone", "mode_since": EIGHT, "opened": EIGHT, "night": NIGHT},
            rule.Alone(alone=True, by="night"),
        ),
        ({"mode": "alone", "night": NIGHT}, rule.Alone(alone=True, by="night")),
        (
            {
                "mode": "alone",
                "mode_since": EIGHT + timedelta(hours=1),
                "opened": EIGHT,
                "night": NIGHT,
            },
            rule.Alone(alone=True, by="word"),
        ),
        (
            {
                "mode": "with-owner",
                "mode_since": EIGHT + timedelta(hours=1),
                "opened": EIGHT,
                "night": NIGHT,
            },
            rule.Alone(alone=False),
        ),
        (
            {"mode": "with-owner", "mode_since": EIGHT - timedelta(days=1)},
            rule.Alone(alone=False),
        ),
    ],
    ids=[
        "no word asks him",
        "a request somebody else wrote asks him",
        "a ticket with no shape yet asks him",
        "his go alone stands with its stop at the plan",
        "his go alone of lem 0.4.26 stays alone",
        "a night's task with no word since its open takes the night's path",
        "a night's task of a record with no moment takes the night's path",
        "his go alone on a night's task sends it alone by his word",
        "his with me on a night's task asks him",
        "his with me of yesterday asks him",
    ],
)
def test_whether_a_task_goes_alone_now(
    fields: dict[str, object], expected: rule.Alone
) -> None:
    assert rule.alone(task(**fields)) == expected
