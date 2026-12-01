"""The frame of the afternoon's page Tasks, from its records: the head, the phone's bar, the
sidebar with what waits for the owner, the bars, the search over every card and the New task
overlay of `fixtures.board.frame`."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from fixtures.board import frame
from fixtures.board.moments import HOST, WORKSPACE
from lem.app.owner import forge
from lem.board.inputs.parts import Note
from lem.board.inputs.switcher import Switcher
from lem.board.views.frame.page import Beside
from lem.board.views.frame.page import frame as framed
from lem.board.views.frame.starved import WARNED
from lem.board.views.frame.status import IDLE, statusbar
from lem.board.views.looked import forge_of
from lem.board.views.world import Forge
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.world import World


def test_the_frame_of_the_afternoons_page_tasks_is_todays(tmp_path: Path) -> None:
    seen = world(tmp_path)
    made = framed(seen, Beside(backlog=4))
    assert made.head == frame.FRAME.head
    assert made.phonebar == frame.FRAME.phonebar
    assert made.topbar == frame.FRAME.topbar
    assert made.statusbar == frame.FRAME.statusbar
    assert made.keys == frame.FRAME.keys
    for one, other in zip(made.sidebar.waits, frame.SIDEBAR.waits, strict=True):
        assert one == other, one.id
    assert made.sidebar == frame.SIDEBAR
    task_rows = tuple(row for row in frame.SEARCH.rows if row.kind == "task")
    assert made.search.rows == task_rows


@pytest.mark.parametrize("joined", (False, True))
@pytest.mark.parametrize("task", (None, "refund-line-on-receipt"))
def test_the_tab_title_names_the_machine_only_on_a_joined_board(
    tmp_path: Path, *, joined: bool, task: str | None
) -> None:
    seen = world(tmp_path)
    seen = replace(seen, viewer=msgspec.structs.replace(seen.viewer, task=task))
    switcher = Switcher(
        name=WORKSPACE, title="Workspaces", host=HOST if joined else None
    )
    made = framed(seen, Beside(switcher=switcher))
    where = f"{HOST}/{WORKSPACE}" if joined else WORKSPACE
    if task:
        assert made.head.title.startswith("DEMO · Refund line on receipt · ")
        assert made.head.title.endswith(f" · Lem · {where}")
    else:
        assert made.head.title == f"DEMO · Tasks · Lem · {where} · 2 build · 5 for you"


def test_the_new_task_overlay_stands_closed_over_the_view_where_the_page_may_act(
    tmp_path: Path,
) -> None:
    """Criterion 1: the frame draws the New task overlay on every view, and its form posts
    the view it was opened over as `in`; a page that may not act has none."""
    seen = world(tmp_path)
    assert framed(seen, Beside()).new_task == frame.NEW_TASK
    waits = replace(seen, viewer=msgspec.structs.replace(seen.viewer, view="waits"))
    overlay = framed(waits, Beside()).new_task
    assert overlay is not None
    assert (overlay.under, overlay.open, overlay.note) == ("waits", False, None)
    away = replace(seen, viewer=msgspec.structs.replace(seen.viewer, may_act=False))
    assert framed(away, Beside()).new_task is None


def test_an_address_with_new_open_draws_the_overlay_open_with_the_starts_note(
    tmp_path: Path,
) -> None:
    """Criterion 11, the page's half: a refused start comes back with `new=open`, and the
    overlay is drawn open with the start's note in it; with no `new=open` it has no note."""
    note = Note(look="bad", icon="alert", word="Not done.", said="Type a few words.")
    seen = world(tmp_path)
    opened = replace(seen, viewer=msgspec.structs.replace(seen.viewer, new_open=True))
    overlay = framed(opened, Beside(), note).new_task
    assert overlay is not None
    assert (overlay.open, overlay.note) == (True, note)
    closed = framed(seen, Beside(), note).new_task
    assert closed is not None
    assert (closed.open, closed.note) == (False, None)


def test_the_status_bar_with_no_pull_request_open_says_so_and_shows_no_age(
    tmp_path: Path,
) -> None:
    """With no task open, the board asks GitHub nothing: the sign's details say that no pull
    request is open, not the age of the last look (10h 51m on 2026-11-30, read as a fault),
    and the sign stays green."""
    seen = world(tmp_path)
    quiet = replace(
        seen,
        tasks=tuple(one for one in seen.tasks if one.record.task.status != "open"),
        demo=False,
        forge=Forge(looked=seen.clock.now - timedelta(hours=10, minutes=51)),
    )
    bar = statusbar(quiet)
    assert bar.look == IDLE
    assert "no pull request is open" in bar.look
    assert bar.looked is None
    assert (bar.missed, bar.warning, bar.bad) == (None, None, None)


# Criterion 2's case: task 117 moves to `open` at 15:27, and the last look, of 06:46, saw it not.
MOVED = datetime(2026, 11, 30, 15, 27, tzinfo=UTC)
MORNING = datetime(2026, 11, 30, 6, 46, tzinfo=UTC)


def open_117(seen: World, now: datetime, forge: Forge) -> World:
    """The afternoon `seen` with one task in `open`, its pull request 117, moved there at
    15:27, the board drawn at `now` with the forge's look `forge`."""
    shown = next(
        one for one in seen.tasks if one.record.landing and one.record.landing.pull
    )
    found = shown.record
    assert found.landing is not None
    assert found.landing.pull is not None
    pull = msgspec.structs.replace(found.landing.pull, number=117)
    record = msgspec.structs.replace(
        found,
        task=msgspec.structs.replace(found.task, status="open", since=MOVED),
        landing=msgspec.structs.replace(found.landing, pull=pull),
    )
    others = tuple(one for one in seen.tasks if one.record.task.status != "open")
    task = msgspec.structs.replace(shown, record=record)
    return replace(
        seen,
        tasks=(task, *others),
        demo=False,
        forge=forge,
        clock=replace(seen.clock, now=now),
    )


def test_the_status_bar_warns_of_an_open_pull_request_that_got_no_look_for_two_intervals(
    tmp_path: Path,
) -> None:
    """Criterion 2: pull request 117 opened at 15:27 and the last look was at 06:46, with no
    duty run; at 15:33, two intervals after the move to the second, the sign gets the wait of
    six minutes and a hover that names 117; a look at 15:34 that saw it takes the warning
    away."""
    afternoon = world(tmp_path)
    morning = Forge(looked=MORNING)
    before = statusbar(open_117(afternoon, MOVED + timedelta(seconds=359), morning))
    assert (before.missed, before.warning, before.bad) == (None, None, None)
    at = datetime(2026, 11, 30, 15, 33, tzinfo=UTC)
    bar = statusbar(open_117(afternoon, at, morning))
    assert bar.missed == 360
    assert bar.warning == f"Pull request 117: {WARNED}"
    assert bar.bad is None
    looked = datetime(2026, 11, 30, 15, 34, tzinfo=UTC)
    slug = open_117(afternoon, looked, morning).tasks[0].record.task.slug
    after = Forge(looked=looked, looks={slug: looked})
    seen = statusbar(open_117(afternoon, looked + timedelta(seconds=10), after))
    assert (seen.looked, seen.look) == (looked, None)
    assert (seen.missed, seen.warning, seen.bad) == (None, None, None)


def test_the_warnings_hover_names_the_last_failed_look_when_it_is_newer_than_the_good_one(
    tmp_path: Path,
) -> None:
    """A look at 13:00 failed with gh's words after the good look of 06:46: at 15:33 the
    warning's hover names it, at its clock time and in the forge's words; a failed look older
    than the good one is not named."""
    afternoon = world(tmp_path)
    at = datetime(2026, 11, 30, 15, 33, tzinfo=UTC)
    words = "gh has no login for GitHub; gh said: gh: authentication required"
    state = tmp_path / "state"
    state.mkdir()
    kept = forge.Look(
        looked=MORNING, failed=datetime(2026, 11, 30, 13, 0, tzinfo=UTC), failure=words
    )
    (state / forge.LOOK).write_bytes(msgspec.json.encode(kept))
    failed = forge_of(state, ())
    assert (failed.looked, failed.failed, failed.failure) == (
        kept.looked,
        kept.failed,
        words,
    )
    bar = statusbar(open_117(afternoon, at, failed))
    assert bar.missed == 360
    assert (
        bar.warning == f"Pull request 117: {WARNED}; the look at 13:00 failed: {words}"
    )
    older = replace(failed, failed=MORNING - timedelta(minutes=6))
    assert (
        statusbar(open_117(afternoon, at, older)).warning
        == f"Pull request 117: {WARNED}"
    )


def test_the_status_bar_names_each_starved_pull_request_and_keeps_a_read_error_in_sight(
    tmp_path: Path,
) -> None:
    """Two starved pull requests are one hover with each number, and the wait the sign shows
    is the longest; with none open, a `forge.json` that does not read is the sign's red words,
    and its details say that no pull request is open."""
    afternoon = world(tmp_path)
    at = datetime(2026, 11, 30, 15, 40, tzinfo=UTC)
    one = open_117(afternoon, at, Forge(looked=MORNING))
    task = one.tasks[0]
    landing = task.record.landing
    assert landing is not None
    assert landing.pull is not None
    other = msgspec.structs.replace(
        task.record,
        task=msgspec.structs.replace(
            task.record.task, slug="other", since=MOVED + timedelta(minutes=5)
        ),
        landing=msgspec.structs.replace(
            landing, pull=msgspec.structs.replace(landing.pull, number=118)
        ),
    )
    two = replace(one, tasks=(*one.tasks, msgspec.structs.replace(task, record=other)))
    bar = statusbar(two)
    assert bar.missed == 13 * 60
    assert bar.warning == f"Pull requests 117 and 118: {WARNED}"
    assert bar.bad is None
    damaged = Forge(problem="Lem could not read the forge facts in forge.json: bad")
    quiet = replace(
        afternoon,
        tasks=tuple(one for one in afternoon.tasks if one.record.task.status != "open"),
        demo=False,
        forge=damaged,
    )
    said = statusbar(quiet)
    assert said.bad == "Lem could not read the forge facts in forge.json: bad"
    assert said.problems == (said.bad,)
    assert said.look == IDLE
