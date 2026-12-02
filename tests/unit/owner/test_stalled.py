"""The row of a due step that a task's session did not start (`model/owner/stalled.py`): shown
for a step of the session in `landing`, `open` and `landed` once the session shows no sign of
work for the guard's 45 minutes, not before; gone when the step moves or a sign shows; none with
a hold, and none for a step of the owner or of the board's server. Its words on the board, in
`lem waiting` and in the Inbox say the step and that the session did not start it."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.owner import briefs
from lem.model.owner import stalled, verbs, waiting
from lem.model.owner.looks import Look, Session
from lem.records.holds import Blocked, Parked
from lem.records.journal.task import OwnerAct, StateNoted
from lem.records.tickets import Ticket
from unit.landing.worlds import MERGED, OPENED, PREPARED, task
from unit.owner.looked import opened, proposed, read

if TYPE_CHECKING:
    from lem.model.owner.looks import Row

QUIET = timedelta(seconds=stalled.QUIET_SECONDS)
LANDED = {**OPENED, "phase": "merged", "merged": MERGED}
SLUG = "gift-note"
# The session opened at MOMENT and its agent lives; its signs do not read.
LIVE = Session(live=True, since=MOMENT)


def rows(found: Look, after: timedelta = QUIET) -> tuple[Row, ...]:
    """The rows of the task `after` its session opened."""
    return waiting.rows((found,), now=MOMENT + after)


def stalled_of(found: Look, after: timedelta = QUIET) -> list[tuple[str, str | None]]:
    """The rows of a due step that did not start: each key and step."""
    return [(row.key, row.step) for row in rows(found, after) if row.stalled]


def reads() -> Look:
    """An open task whose merge agent's read is due, its session live and quiet."""
    return replace(opened(proposed=proposed()), session=LIVE)


def landed(*, ticket: bool) -> Look:
    """A landed task whose cleanup is due, with its worktree there: its session's to clean
    when it has a tracker ticket, else the board's server's."""
    record = task("landed", **LANDED)
    if ticket:
        found = Ticket(tracker="linear", id="ENG-1")
        record = replace(record, task=replace(record.task, ticket=found))
    return Look(record=record, session=LIVE, worktree=True)


def test_a_due_merge_read_that_the_session_did_not_start_shows_after_45_minutes() -> (
    None
):
    """Trace 2 of the inventory: the merge read was due, and the session showed no sign."""
    found = reads()
    assert stalled_of(found, QUIET - timedelta(seconds=1)) == []
    assert stalled_of(found) == [(f"stopped:{SLUG}", "merge-review")]
    (row,) = rows(found)
    assert (row.kind, row.since) == ("stopped", MOMENT)
    record = found.record
    said = verbs.verb(row, record.task, record.landing)
    assert said == "Its step merge-review is due, and its session did not start it"
    entry = briefs.entry_of(row, found)
    assert (entry.need, entry.since, entry.verb, entry.open) == (
        "stalled",
        MOMENT,
        said,
        None,
    )


def test_a_landing_that_prepares_shows_a_step_of_its_landing() -> None:
    found = Look(record=task(**PREPARED), session=LIVE)
    assert stalled_of(found) == [(f"stopped:{found.record.task.slug}", None)]
    (row,) = rows(found)
    said = verbs.verb(row, found.record.task, found.record.landing)
    assert said == "A step of its landing is due, and its session did not start it"


def test_a_landed_task_whose_cleanup_is_its_sessions_shows_and_the_servers_does_not() -> (
    None
):
    found = landed(ticket=True)
    assert stalled_of(found) == [(f"stopped:{found.record.task.slug}", "clean")]
    assert stalled_of(landed(ticket=False)) == []
    gone = replace(landed(ticket=True), worktree=False)
    assert stalled_of(gone) == []


def test_the_row_goes_when_a_sign_of_work_shows() -> None:
    found = reads()
    later = MOMENT + timedelta(minutes=20)
    signed = replace(LIVE, signs=True, sign=later)
    assert stalled_of(replace(found, session=signed)) == []
    assert stalled_of(
        replace(found, session=signed), QUIET + timedelta(minutes=20)
    ) == [(f"stopped:{SLUG}", "merge-review")]
    unread = replace(LIVE, signs=False, sign=later)
    assert stalled_of(replace(found, session=unread)) != []
    for busy in (replace(LIVE, working=True), replace(LIVE, shell=True)):
        assert stalled_of(replace(found, session=busy)) == []
    record = found.record
    work = StateNoted(at=MOMENT + timedelta(minutes=10), status="open", line="read")
    worked = replace(record, journal=(*record.journal, work))
    assert stalled_of(replace(found, record=worked)) == []
    click = OwnerAct(at=MOMENT + timedelta(minutes=10), act="session", via="local")
    clicked = replace(record, journal=(*record.journal, click))
    assert stalled_of(replace(found, record=clicked)) != []


def test_the_row_goes_when_the_step_moves_to_the_server_or_the_owner() -> None:
    found = reads()
    landing = found.record.landing
    assert landing is not None
    merged_by_server = replace(landing, reads=(read("merge"),))
    called = replace(landing, reads=(read("call"),))
    for moved in (merged_by_server, called):
        record = replace(found.record, landing=moved)
        assert stalled_of(replace(found, record=record)) == []


@pytest.mark.parametrize(
    "hold",
    [
        Parked(since=MOMENT, words="the owner holds it"),
        Blocked(why="the base is red", fix="wait", since=MOMENT),
    ],
    ids=["parked", "blocked"],
)
def test_a_task_with_a_hold_has_no_row_of_a_step_that_did_not_start(
    hold: Parked | Blocked,
) -> None:
    found = reads()
    record = replace(found.record, task=replace(found.record.task, hold=hold))
    assert stalled_of(replace(found, record=record)) == []


def test_a_session_the_list_cannot_see_or_that_is_gone_has_no_such_row() -> None:
    found = reads()
    assert stalled_of(replace(found, session=None)) == []
    gone = replace(found, session=Session(live=False, since=MOMENT))
    assert [row.key for row in rows(gone)] == [f"session:{SLUG}"]
    assert stalled_of(gone) == []
