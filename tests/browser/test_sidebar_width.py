"""Hold the sidebar's width (task board-quirks-copy-mark-and-spacing, criterion 4): it opens at
200 px, the owner drags its right edge to any width from 168 to 320 px, the board keeps his width
on the device after a reload, and the edge shows a resize cursor and no icon. A drag that leaves
the stage under 760 px gives the task's panel the narrow stage's rules (the whole stage, no grip),
whatever the sidebar's width (decision 3).

On 0.4.25 the sidebar took a fixed 252 px (216 px under 1100 px of window), and the panel's
narrow rules read the window's width less that fixed sidebar."""

import json
from typing import TYPE_CHECKING
from urllib.parse import unquote

from playwright.sync_api import expect

from browser.board_ui import RECEIPT, box, visit
from browser.chromium import DESKTOP

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from browser.conftest import OpenWindow
    from browser.server import Board

GRIP = "#side-grip"
NEAR = 1
# A window where a sidebar of 200 px leaves the stage its column for the panel (800 px) and one
# of 280 px does not (720 px).
NARROWING = (1000, 800)


def side_width(page: Page) -> float:
    return box(page.locator("#side"))[2]


def drag(page: Page, to: float) -> None:
    """Drag the sidebar's edge from where it stands to `to` px from the window's left."""
    x, y, width, height = box(page.locator(GRIP))
    page.mouse.move(x + width / 2, y + height / 2)
    page.mouse.down()
    page.mouse.move((x + to) / 2, y + height / 2, steps=4)
    page.mouse.move(to, y + height / 2, steps=4)
    page.mouse.up()


def kept(page: Page) -> object:
    """The sidebar's width as the cookie keeps it."""
    for cookie in page.context.cookies():
        if cookie["name"] == "lem_board":
            return json.loads(unquote(cookie["value"])).get("sw")
    return None


def near(found: float, wanted: float) -> None:
    assert abs(found - wanted) <= NEAR, (found, wanted)


def test_the_sidebar_opens_at_200_px_and_keeps_a_dragged_width_after_a_reload(
    board: Board, window: OpenWindow
) -> None:
    page = window(DESKTOP).pages[0]
    visit(page, f"{board.url}/", "#kanban")
    near(side_width(page), 200)
    grip = page.locator(GRIP)
    expect(grip).to_have_css("cursor", "col-resize")
    expect(grip.locator("svg")).to_have_count(0)
    drag(page, 280)
    near(side_width(page), 280)
    assert kept(page) == 280
    page.reload()
    expect(page.locator("#kanban")).to_be_visible()
    near(side_width(page), 280)
    drag(page, 100)
    near(side_width(page), 168)
    assert kept(page) == 168
    drag(page, 600)
    near(side_width(page), 320)
    assert kept(page) == 320


def test_a_drag_of_the_sidebar_across_the_stages_narrow_line_moves_the_panel_with_it(
    board: Board, window: OpenWindow
) -> None:
    """Decision 3: at 1000 px of window a sidebar of 280 px leaves 720 px of stage, so the panel
    takes the whole stage with no grip; back at 200 px it is a column with its grip again."""
    page = window(NARROWING).pages[0]
    visit(page, board.task(RECEIPT), "#task .panel")
    panel = page.locator("#task .panel")
    stage = page.locator("#stage")
    assert box(panel)[2] < box(stage)[2] - NEAR
    expect(page.locator(".p-grip")).to_be_visible()
    drag(page, 280)
    near(box(panel)[2], box(stage)[2])
    expect(page.locator(".p-grip")).to_be_hidden()
    drag(page, 200)
    near(side_width(page), 200)
    assert box(panel)[2] < box(stage)[2] - NEAR
    expect(page.locator(".p-grip")).to_be_visible()
    assert kept(page) == 200


def test_the_folded_rail_and_the_phones_drawer_have_no_grip(
    board: Board, window: OpenWindow
) -> None:
    page = window(DESKTOP).pages[0]
    visit(page, f"{board.url}/", "#kanban")
    page.locator("#side-fold").click()
    expect(page.locator("#shell.railed")).to_be_visible()
    expect(page.locator(GRIP)).to_be_hidden()
    near(side_width(page), 56)
    phone = window((375, 812), phone=True).pages[0]
    visit(phone, f"{board.url}/", "#kanban")
    phone.locator('[data-action="drawer#open"]').tap()
    expect(phone.locator(GRIP)).to_be_hidden()
