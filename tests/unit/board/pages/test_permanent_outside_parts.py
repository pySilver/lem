"""No element the morph keeps (`data-turbo-permanent`) stands inside a part the stream pushes
(criterion 4 of the board's status said once, the details' "last change"): Turbo's stream renderer
puts a copy in place of a permanent element that a pushed part holds, and the original leaves the
page. For the live sign, the copy's controller opens a new stream that names the page's old
version, the server answers with a refresh of the whole page, and the details forget the last
change; the new controller also knows no post the old one held, so that refresh stopped the start
of a task from the backlog (2026-12-01). The afternoon's pages as the board draws them, in every view, with a task's panel on each
of its tabs and with the New task overlay open; and the same page a minute later, as the stream
compares the two."""

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from fixtures.board import panel
from fixtures.board.moments import NOW
from fixtures.board.shown import VIEWER
from lem.board.pages import parts, reader, render
from lem.board.views import pages
from lem.board.views.world import Clock
from unit.board.pages.markup import Parsed
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.layout import Viewer
    from lem.board.views.world import World
    from unit.board.pages.markup import Node

MINUTE = timedelta(minutes=1)
VIEWERS = (
    pytest.param(msgspec.structs.replace(VIEWER, view="tasks"), id="tasks"),
    pytest.param(msgspec.structs.replace(VIEWER, view="waits"), id="waits"),
    pytest.param(msgspec.structs.replace(VIEWER, view="backlog"), id="backlog"),
    pytest.param(msgspec.structs.replace(VIEWER, view="activity"), id="activity"),
    pytest.param(msgspec.structs.replace(VIEWER, view="done"), id="done"),
    pytest.param(
        msgspec.structs.replace(VIEWER, task=panel.SLUG, tab="overview"),
        id="panel-overview",
    ),
    pytest.param(
        msgspec.structs.replace(VIEWER, task=panel.SLUG, tab="criteria"),
        id="panel-criteria",
    ),
    pytest.param(
        msgspec.structs.replace(VIEWER, task=panel.SLUG, tab="checks"),
        id="panel-checks",
    ),
    pytest.param(
        msgspec.structs.replace(VIEWER, task=panel.SLUG, tab="merge"),
        id="panel-merge",
    ),
    pytest.param(
        msgspec.structs.replace(VIEWER, view="waits", new_open=True), id="new-task"
    ),
)


def page_of(seen: World) -> str:
    """The HTML of the page the world's viewer asks for, as the board draws it."""
    return render.section("page.html", pages.page(seen))


def name_of(node: Node) -> str:
    """The element's id, or its tag when it has none."""
    return node.attrs.get("id") or node.tag


def kept_in_parts(node: Node, part: str | None = None) -> list[tuple[str, str]]:
    """Each permanent element inside a part, under `node`, with the innermost part that holds
    it; `part` is the innermost part around `node`."""
    found: list[tuple[str, str]] = []
    for kid in node.children:
        if isinstance(kid, str):
            continue
        if part is not None and reader.PERMANENT in kid.attrs:
            found.append((part, name_of(kid)))
        around = name_of(kid) if reader.PART in kid.attrs else part
        found.extend(kept_in_parts(kid, around))
    return found


@pytest.mark.parametrize("viewer", VIEWERS)
def test_no_part_of_a_board_page_holds_a_permanent_element(
    tmp_path: Path, viewer: Viewer
) -> None:
    """The class of the defect, for every template a board page draws: the parts hold no
    permanent element, so no push takes one away."""
    root = Parsed(page_of(world(tmp_path, viewer))).root
    assert root.all(id_="live-studio-shop")
    assert not kept_in_parts(root)


@pytest.mark.parametrize("viewer", VIEWERS)
def test_a_minute_later_only_parts_change_and_none_of_them_holds_the_live_sign(
    tmp_path: Path, viewer: Viewer
) -> None:
    """A moving clock changes the server's facts of the status bar at each draw. The page
    outside every part stays the same, so the stream pushes parts and refreshes nothing, and
    no part it pushes holds the live sign or another permanent element."""
    seen = world(tmp_path, viewer)
    later = replace(seen, clock=Clock(now=NOW + MINUTE, zone=seen.clock.zone))
    before = parts.drawn(page_of(seen))
    after = parts.drawn(page_of(later))
    assert after.rest == before.rest
    going = parts.pushed(before, after)
    assert going is not None
    assert not [part.id for part in going if reader.PERMANENT in part.html]
    assert "status-facts" in [part.id for part in going]
