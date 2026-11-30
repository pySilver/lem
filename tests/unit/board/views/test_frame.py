"""The frame of the afternoon's page Tasks, from its records: the head, the phone's bar, the
sidebar with what waits for the owner, the bars, the search over every card and the New task
overlay of `fixtures.board.frame`."""

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from fixtures.board import frame
from fixtures.board.moments import HOST, WORKSPACE
from lem.board.inputs.parts import Note
from lem.board.inputs.switcher import Switcher
from lem.board.views.frame.page import Beside
from lem.board.views.frame.page import frame as framed
from lem.board.views.frame.status import statusbar
from lem.board.views.world import Forge
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path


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
    """With no task open, the board asks GitHub nothing: its status bar says that no pull
    request is open, not the age of the last look (10h 51m on 2026-11-30, read as a fault)."""
    seen = world(tmp_path)
    quiet = replace(
        seen,
        tasks=tuple(one for one in seen.tasks if one.record.task.status != "open"),
        demo=False,
        forge=Forge(looked=seen.clock.now - timedelta(hours=10, minutes=51)),
    )
    bar = statusbar(quiet)
    assert "no pull request is open" in bar.forge.lower()
    assert "ago" not in bar.forge
    assert "10h" not in bar.forge
    assert bar.forge_when is None
    assert not bar.forge_bad
