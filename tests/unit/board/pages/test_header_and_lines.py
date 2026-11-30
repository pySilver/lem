"""The bar above every view names the view and holds no status, and each column of Tasks says its
own under its name (criteria 1, 2, 3 and 6 of the board's status said once): the afternoon's pages
as the board draws them, read back from their markup."""

from typing import TYPE_CHECKING

import msgspec
import pytest

from fixtures.board import columns, frame
from fixtures.board.shown import VIEWER
from lem.board.inputs.page import Page
from lem.board.inputs.tasks import Said, Tasks
from lem.board.pages import render
from lem.board.views import pages
from unit.board.pages.markup import Parsed
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.text import View
    from unit.board.pages.markup import Node

# The status the bar above Tasks said before (the owner's picture of 2026-11-30): none of it
# shows in the bar of any view.
GONE = (
    "builds",
    "in checks and review",
    "queued",
    "proposed",
    "checked",
    "landed today",
    "wait for you",
)
TITLES = (
    ("tasks", "Tasks"),
    ("waits", "Waits for you"),
    ("backlog", "Backlog"),
    ("activity", "Activity"),
    ("done", "Older ended tasks"),
)


def drawn(tmp_path: Path, view: View) -> Node:
    """The afternoon's page of `view`, as the board draws it."""
    viewer = msgspec.structs.replace(VIEWER, view=view)
    return Parsed(render.section("page.html", pages.page(world(tmp_path, viewer)))).root


@pytest.mark.parametrize(("view", "title"), TITLES)
def test_the_bar_of_every_view_names_it_and_holds_no_status(
    tmp_path: Path, view: View, title: str
) -> None:
    bar = drawn(tmp_path, view).one(id_="bar")
    assert bar.one(tag="h1").words() == title
    assert bar.one(cls="bar-base").words() == "land on main"
    assert bar.one(cls="bar-search").attrs["aria-label"] == "Search"
    assert bar.one(cls="bar-new").attrs["aria-label"] == "New task"
    assert not bar.all(cls="chip")
    assert not bar.all(cls="sum")
    said = bar.words()
    assert said.removeprefix(title) == "land on main"
    assert not [gone for gone in GONE if gone in said]


def test_each_column_of_tasks_says_its_own_line_under_its_name(tmp_path: Path) -> None:
    page = drawn(tmp_path, "tasks")
    heads = {
        key: page.one(id_=f"col-head-{key}")
        for key in ("you", "build", "checks", "done")
    }
    assert heads["build"].one(cls="col-line").words() == "2 at work"
    assert heads["done"].one(cls="col-line").words() == "2 landed today"
    assert not heads["you"].all(cls="col-line")
    assert not heads["checks"].all(cls="col-line")


def test_a_pull_request_that_is_not_green_is_amber_in_its_columns_line() -> None:
    line = (
        Said(words="1 pull request open, green"),
        Said(words="1 not green", look="you"),
    )
    checks = msgspec.structs.replace(columns.CHECKS, line=line)
    shown = Tasks(columns=(columns.YOU, columns.BUILD, checks, columns.DONE))
    page = Parsed(render.section("page.html", Page(frame=frame.FRAME, tasks=shown)))
    said = page.root.one(id_="col-line-checks")
    assert said.words() == "1 pull request open, green · 1 not green"
    assert said.attrs["title"] == "1 pull request open, green · 1 not green"
    amber = said.one(tag="span", cls="a-you")
    assert amber.words() == "1 not green"
    assert [part.attrs.get("class") for part in said.all(tag="span")] == [None, "a-you"]


def test_waits_for_you_counts_its_tasks_in_its_own_heading(tmp_path: Path) -> None:
    page = drawn(tmp_path, "waits")
    now = page.one(id_="waits-now")
    assert now.words() == "Now 5"
    assert now.attrs["title"] == "The most pressing first"
    assert page.one(id_="parked").one(cls="lane-head").words() == "Parked 2"
