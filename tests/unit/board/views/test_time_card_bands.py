"""The builders' lane of the time card when its spans overlap: two builders at one moment, and
the tester's last run beside the writer's and a builder's. Each stretch takes a band of its own
among those it overlaps, so that none covers another for the mouse or for touch."""

from datetime import UTC, datetime

import msgspec

from fakes.records import record
from lem.board.views.timeline import card, frame, shapes
from lem.board.views.world import Clock
from lem.records.journal.task import StateNoted
from lem.records.work import Span


def at(clock: str) -> datetime:
    """The moment `10:05` of the task's day, in UTC."""
    hours, minutes = (int(part) for part in clock.split(":"))
    return datetime(2026, 12, 10, hours, minutes, tzinfo=UTC)


def builder(job: str, start: str, end: str) -> Span:
    """A span of the builders' lane: a task of the plan (`task 1 of 2`) or a builder's job."""
    name = "task" if job.startswith("task ") else "builder"
    return Span(name=name, job=job, start=at(start), end=at(end))


def test_spans_that_overlap_on_a_lane_each_take_a_band() -> None:
    spans = (
        builder("task 1 of 2", "10:05", "10:40"),
        builder("task 2 of 2", "10:10", "10:30"),
        builder("the tests", "11:00", "11:30"),
        builder("the docs", "11:05", "11:25"),
        builder("task 2 of 2", "11:10", "11:20"),
    )
    made = record(status="building", opened=at("10:00"), since=at("10:00"))
    task = msgspec.structs.replace(made.task, spans=spans)
    built = StateNoted(at=at("10:00"), status="building", line="the build begins")
    found = msgspec.structs.replace(made, task=task, journal=(built,))
    now = at("11:45")
    drawn = frame.frame_of(found, now)
    time = card.time_card(found, "lead", drawn, Clock(now=now, zone=UTC))
    lane = next(track for track in time.tracks if track.key == shapes.BUILDERS)
    assert [(spell.head, spell.band, spell.bands) for spell in lane.spells] == [
        ("The builders · Task 1 of 2", 0, 2),
        ("The builders · Task 2 of 2", 1, 2),
        ("The builders · The tests", 0, 3),
        ("The builders · The docs", 1, 3),
        ("The builders · Task 2 of 2", 2, 3),
    ]
    assert lane.bands == 3
