"""A task of an older release runs on (`docs/plans/2026-12-08-a-release-stops-no-task.md`,
criteria 1 and 2): no release stops it, and the stop that an older Lem put on a task that is not
ended is read gone, its park given back, while a dropped or landed task keeps it."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.command import lem
from fakes.records import MOMENT, record
from lem.records.holds import Parked, ReleaseHold
from lem.records.journal.task import StateNoted
from lem.records.record import Record
from lem.store import places, tasks
from lem.store.old_stop import LINE
from unit.task.spaces import read, result, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.task import Status

STOPPED = MOMENT + timedelta(days=2)
STOP = ReleaseHold(
    began="0.4.25",
    running="0.4.27",
    say="gift-note began on Lem 0.4.25: /lem drop gift-note, then /lem resume gift-note",
    since=STOPPED,
)
REPORT = "the report is written"


def stored(where: places.Workspace, slug: str) -> Record:
    """The record of `slug` as its file holds it, with no read of the store over it."""
    path = places.task_folder(where.state, slug) / tasks.RECORD
    return msgspec.json.decode(path.read_bytes(), type=Record)


def made(
    where: places.Workspace,
    slug: str,
    status: Status,
    journal: tuple[StateNoted, ...] = (),
) -> None:
    """A task `slug` begun on Lem 0.4.25 in `status`, with the stop of Lem 0.4.27 on it."""
    begun = replace(record(slug, status=status, hold=STOP), release="0.4.25")
    tasks.create(where.state, replace(begun, journal=journal))


def moved_to_ready(where: places.Workspace, slug: str) -> dict[str, object]:
    """`lem task move SLUG ready --line REPORT`, which completes."""
    ran = lem("task", "move", slug, "ready", "--line", REPORT, cwd=where.checkout)
    assert ran.code == 0, ran
    return result(ran)


def test_a_task_begun_two_releases_back_moves_and_gets_no_stop(tmp_path: Path) -> None:
    """Criterion 1: export-notes opened on Lem 0.4.25 and is building; this Lem moves it."""
    where = workspace(tmp_path / "shop")
    begun = record("export-notes", status="building")
    tasks.create(where.state, replace(begun, release="0.4.25"))
    assert moved_to_ready(where, "export-notes")["status"] == "ready"
    after = stored(where, "export-notes")
    assert (after.task.status, after.task.hold, after.release) == (
        "ready",
        None,
        "0.4.25",
    )


def test_the_stop_of_an_older_lem_is_read_gone_and_the_next_move_writes_that(
    tmp_path: Path,
) -> None:
    """Criterion 2: gift-note is building and holds the stop that Lem 0.4.27 put on it."""
    where = workspace(tmp_path / "shop")
    made(where, "gift-note", "building")
    found = read(where, "gift-note")
    assert found.task.hold is None
    assert found.journal[-1] == StateNoted(at=STOPPED, status="building", line=LINE)
    assert read(where, "gift-note") == found
    assert isinstance(stored(where, "gift-note").task.hold, ReleaseHold)
    moved_to_ready(where, "gift-note")
    after = stored(where, "gift-note")
    assert (after.task.status, after.task.hold) == ("ready", None)
    lines = [entry.line for entry in after.journal if isinstance(entry, StateNoted)]
    assert lines == [LINE, REPORT]


def test_a_queued_task_the_stop_held_reads_as_queued_with_no_hold(
    tmp_path: Path,
) -> None:
    """Criterion 2, the read every scan passes: a queued task reads as one that waits for its
    turn, and its next write of any command keeps that form."""
    where = workspace(tmp_path / "shop")
    made(where, "card-export", "queued")
    found = read(where, "card-export")
    assert (found.task.status, found.task.hold) == ("queued", None)
    tasks.update(where.state, "card-export", lambda one: one, found.revision)
    assert stored(where, "card-export").task.hold is None


def test_a_park_the_stop_replaced_comes_back(tmp_path: Path) -> None:
    """Criterion 2: the owner parked gift-note, and an older Lem then stopped it; the newest
    state entry of all is the park's, so the park comes back with its moment and his words."""
    where = workspace(tmp_path / "shop")
    park = StateNoted(at=MOMENT, status="queued", hold="parked", line="after the sale")
    made(where, "gift-note", "queued", (park,))
    found = read(where, "gift-note")
    assert found.task.hold == Parked(since=MOMENT, words="after the sale")
    assert found.journal[-1] == StateNoted(
        at=STOPPED, status="queued", hold="parked", line=LINE
    )


def test_a_park_the_owner_ended_before_the_stop_does_not_come_back(
    tmp_path: Path,
) -> None:
    """A resume writes a state entry with no hold, newer than the park: the park was ended."""
    where = workspace(tmp_path / "shop")
    park = StateNoted(at=MOMENT, status="queued", hold="parked", line="after the sale")
    resumed = StateNoted(
        at=MOMENT + timedelta(hours=1), status="queued", line="resumed"
    )
    made(where, "gift-note", "queued", (park, resumed))
    assert read(where, "gift-note").task.hold is None


def test_a_dropped_or_landed_task_keeps_the_stop(tmp_path: Path) -> None:
    """Criterion 2: card-titles was dropped under the stop, so it stays dropped with the hold
    that its resume reads (`app/tasks/resume.py`); a landed task keeps it too."""
    where = workspace(tmp_path / "shop")
    made(where, "card-titles", "dropped")
    made(where, "old-report", "landed")
    for slug in ("card-titles", "old-report"):
        found = read(where, slug)
        assert found.task.hold == STOP
        assert found.journal == ()
