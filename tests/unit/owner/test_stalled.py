"""The row of a due step that a task's session did not start (`model/owner/stalled.py`): only in
`open`, and in `landed` while the worktree is there, which the guard does not watch; shown once
the session's signs read and show no work for the guard's 45 minutes, not before; gone when the
step moves or a sign shows; none with a hold, none while anything of the task waits for the
owner (a card of its session that stays open past 45 minutes), none when the signs do not read,
and none for a step of the owner, of the board's server, or a wait. Its words on the board, in
`lem waiting` and in the Inbox say the step and that the session did not start it."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.owner import briefs
from lem.model.owner import due, stalled, verbs, waiting
from lem.model.owner.looks import Look, MergeBasis, Session
from lem.model.task import span_forms
from lem.records.holds import Blocked, Parked
from lem.records.journal.task import OwnerAct, StateNoted
from lem.records.landing.merge import MergeAccepted, MergeIntent
from lem.records.landing.propose import GapRound
from lem.records.questions import Question
from lem.records.tickets import Ticket
from lem.records.work import Span
from unit.landing.worlds import MERGED, OPENED, PREPARED, task
from unit.owner.looked import BASE, TIP, TREE, opened, proposed, read

if TYPE_CHECKING:
    from lem.model.owner.looks import Row

QUIET = timedelta(seconds=stalled.QUIET_SECONDS)
LANDED = {**OPENED, "phase": "merged", "merged": MERGED}
SLUG = "gift-note"
# The session opened at MOMENT, its agent lives, and its signs read: its newest sign is its open.
LIVE = Session(live=True, since=MOMENT, signs=True, sign=MOMENT)
GAP = "No test runs the new verb restart; add one that asserts the new pid."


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


@pytest.mark.parametrize("status", ["building", "ready", "landing"])
def test_the_guards_states_get_no_such_row(status: str) -> None:
    """The guard watches them: its message, fresh session and stop are the signal."""
    record = task(**PREPARED) if status == "landing" else task(status)
    assert stalled_of(Look(record=record, session=LIVE), 3 * QUIET) == []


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
    signed = replace(LIVE, sign=later)
    assert stalled_of(replace(found, session=signed)) == []
    assert stalled_of(
        replace(found, session=signed), QUIET + timedelta(minutes=20)
    ) == [(f"stopped:{SLUG}", "merge-review")]
    for busy in (replace(LIVE, working=True), replace(LIVE, shell=True)):
        assert stalled_of(replace(found, session=busy)) == []
    record = found.record
    work = StateNoted(at=MOMENT + timedelta(minutes=10), status="open", line="read")
    worked = replace(record, journal=(*record.journal, work))
    assert stalled_of(replace(found, record=worked)) == []
    click = OwnerAct(at=MOMENT + timedelta(minutes=10), act="session", via="local")
    clicked = replace(record, journal=(*record.journal, click))
    assert stalled_of(replace(found, record=clicked)) != []


def test_signs_that_do_not_read_are_unknown_and_give_no_row() -> None:
    found = reads()
    for unread in (replace(LIVE, signs=False), replace(LIVE, sign=None)):
        assert stalled_of(replace(found, session=unread), 3 * QUIET) == []


def test_the_row_goes_when_the_step_moves_to_the_server_or_the_owner() -> None:
    found = reads()
    landing = found.record.landing
    assert landing is not None
    merged_by_server = replace(landing, reads=(read("merge"),))
    called = replace(landing, reads=(read("call"),))
    for moved in (merged_by_server, called):
        record = replace(found.record, landing=moved)
        assert stalled_of(replace(found, record=record)) == []


def test_a_card_of_its_session_that_stays_open_past_45_minutes_wins() -> None:
    """The read of 2026-12-02, finding 5: the stalled row hid an answerable card."""
    card = Question(
        id="page-7",
        topic="card",
        question="which name?",
        options=("a", "b"),
        asked=MOMENT,
    )
    found = reads()
    record = replace(found.record, task=replace(found.record.task, questions=(card,)))
    asking = replace(
        found, record=record, session=replace(LIVE, cards=frozenset({card.id}))
    )
    assert [row.kind for row in rows(asking, 2 * QUIET)] == ["card"]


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


def test_a_gap_whose_builder_works_is_a_wait_that_nobody_takes() -> None:
    """The read's first should: the gap a read names is `gap` while it is due, and a wait while
    its builder works, as `lem land next` says."""
    proposal = replace(proposed(), careful=True)
    named = replace(read("call", why=f"Gap: {GAP}"), gap=GAP)
    gap_round = GapRound(tip=TIP, gap=GAP, at=MOMENT)
    record = opened(proposed=proposal, reads=(named,), gap_round=gap_round).record
    works = (Span(name="builder", job=span_forms.GAP_JOB, start=MOMENT),)
    record = replace(record, task=replace(record.task, spans=works))
    basis = MergeBasis(tree=TREE, base=BASE, land="agent", careful="agent")
    building = Look(record=record, basis=basis, session=LIVE)
    found = due.due_of(building)
    assert found is not None
    assert (found.step, due.actor_of(building)) == ("wait", None)
    assert stalled_of(building, 3 * QUIET) == []


def test_a_merge_githubs_queue_took_is_the_servers_bookkeeping() -> None:
    accepted = MergeAccepted(tip=TIP, at=MOMENT, queued="the merge queue")
    queued = opened(proposed=proposed(), reads=(read("merge"),), accepted=accepted)
    found = due.due_of(queued)
    assert found is not None
    assert (found.step, due.actor_of(queued), due.server_merges(queued)) == (
        "merged",
        "server",
        True,
    )


def test_a_merge_call_with_no_answer_keeps_his_recovery_row_alone() -> None:
    intent = MergeIntent(tip=TIP, by="merger", via="server", at=MOMENT)
    lost = replace(
        opened(proposed=proposed(), reads=(read("merge"),), intent=intent),
        session=LIVE,
    )
    assert due.actor_of(lost) == "owner"
    assert [(row.kind, row.stalled) for row in rows(lost, 3 * QUIET)] == [
        ("merge", False)
    ]
