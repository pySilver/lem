"""Read the card Where the time went of a task in a card too narrow for its lanes: the chart keeps
the width at which its marks stand apart and scrolls sideways inside its card, from the task's
start, with the names of the rows, the day, the card's title and its legend kept where they are and
a fade at the edge it cuts, and the page around it never scrolls sideways. In a window of 1440 px
the chart fills its card as it did, with nothing to scroll and no fade.

The owner's phone squeezed a task of 9h 03m into lanes of about 236 px, and the marks of the
checks and the review touched and overlapped."""

from typing import TYPE_CHECKING

from playwright.sync_api import expect

from browser.board_ui import RECEIPT, visit
from browser.chromium import DESKTOP

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board

SCROLL = "#tl-card .tt-scroll"
# The width the lanes keep (`--tt-room` of board.css).
ROOM = 360
PHONES = ((375, 812), (390, 844), (430, 932))
# A desktop window whose task panel gives the card less than the lanes and their names need. With
# the sidebar at its 200 px, the panel stands beside the board from a window of 960 px, and its card
# is 463 px wide at 960 px, 473 px at 970 px, 503 px at 1000 px and 527 px at 1440 px; the lanes
# need a card of about 498 px (measured on this fixture, 2026-12-07).
NARROW = (970, 900)
STATE = """(box) => {
  const card = box.closest('.card');
  const at = (part) => card.querySelector(part).getBoundingClientRect();
  return {
    page: document.documentElement.scrollWidth - window.innerWidth,
    over: box.scrollWidth - box.clientWidth,
    tall: box.scrollHeight - box.clientHeight,
    lanes: at('.tt-track').width,
    name: at('.tt-label').left,
    day: at('.tt-day').left,
    head: at('.card-head').left,
    headEnd: at('.card-head').right,
    plotEnd: at('.tt-plot').right,
    boxEnd: box.getBoundingClientRect().right,
    lastTick: at('.tl-tick.last').right,
    scrolled: box.scrollLeft,
  };
}"""
TO_END = "(box) => { box.scrollLeft = box.scrollWidth; }"


def state(chart: Locator) -> dict[str, float]:
    return chart.evaluate(STATE)


def opened(page: Page, board: Board) -> Locator:
    visit(page, board.task(RECEIPT, "/timeline"), "#tl-card")
    return page.locator(SCROLL)


def scrolls_sideways(chart: Locator, where: tuple[int, int]) -> None:
    """The chart opens at the task's start with a fade at its right edge; scrolled to its end, it
    shows the axis's last time, fades at its start, and its names, day and head stay put."""
    expect(chart).to_have_attribute("data-js-cut-end", "")
    expect(chart).not_to_have_attribute("data-js-cut-start", "")
    first = state(chart)
    assert first["page"] <= 0, (where, first)
    assert first["over"] > 0, (where, first)
    assert first["tall"] <= 0, (where, first)
    assert first["lanes"] >= ROOM, (where, first)
    assert first["scrolled"] == 0, (where, first)
    assert first["lastTick"] > first["boxEnd"], (where, first)

    chart.evaluate(TO_END)
    expect(chart).to_have_attribute("data-js-cut-start", "")
    expect(chart).not_to_have_attribute("data-js-cut-end", "")
    last = state(chart)
    assert last["page"] <= 0, (where, last)
    assert last["scrolled"] > 0, (where, last)
    assert last["lastTick"] <= last["boxEnd"], (where, last)
    for kept in ("name", "day", "head"):
        assert last[kept] == first[kept], (where, kept, first, last)


def test_the_time_card_scrolls_sideways_in_a_narrow_card_on_any_screen(
    board: Board, window: OpenWindow
) -> None:
    for screen in PHONES:
        scrolls_sideways(opened(window(screen, phone=True).pages[0], board), screen)
    scrolls_sideways(opened(window(NARROW).pages[0], board), NARROW)


def test_the_time_card_fills_a_wide_card_with_nothing_to_scroll(
    board: Board, window: OpenWindow
) -> None:
    chart = opened(window(DESKTOP).pages[0], board)
    expect(chart).not_to_have_attribute("data-js-cut-end", "")
    expect(chart).not_to_have_attribute("data-js-cut-start", "")
    found = state(chart)
    assert found["over"] <= 0, found
    assert found["tall"] <= 0, found
    assert found["lanes"] > ROOM, found
    assert abs(found["plotEnd"] - found["headEnd"]) < 1, found
