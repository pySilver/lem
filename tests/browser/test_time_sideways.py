"""Read the card Where the time went of a task in a card too narrow for its lanes: the lanes keep
60 px for each hour of the axis, and at least 360 px, so that two marks 10 minutes or more apart
stand apart; the chart scrolls sideways inside its card, from the task's start, with the names of
the rows, the day, the card's title and its legend kept where they are and a fade at the edge it
cuts, and the page around it never scrolls sideways. A long task's chart scrolls in a window of
1440 px too; the chart of a task whose axis is 6 hours or less fills its card there, with nothing
to scroll and no fade.

The owner's phone squeezed a task of 9h 03m into lanes of about 236 px, and the marks of the
checks and the review touched and overlapped."""

from typing import TYPE_CHECKING

from playwright.sync_api import expect

from browser.board_ui import GIFT, RECEIPT, visit
from browser.chromium import DESKTOP

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board

SCROLL = "#tl-card .tt-scroll"
# The least width the lanes keep (`--tt-room` of board.css).
LEAST = 360
# The receipt's task runs 10h 10m on an axis of 12 hours, so its lanes keep 60 px for each hour.
LONG = 12 * 60
# Its two review marks stand 12 minutes apart: 6 px apart on lanes of 360 px, under the 10 px of
# a mark.
APART_MS = 10 * 60 * 1000
PHONE = (390, 844)
PHONES = ((375, 812), PHONE, (430, 932))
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
# Each two marks of a lane at least `apart` ms apart, with how far their boxes overlap (above
# zero when they do).
PAIRS = """(box, apart) => {
  const found = [];
  for (const track of box.querySelectorAll('.tt-track')) {
    const marks = [...track.querySelectorAll('.tt-mark')].map((mark) => ({
      id: mark.id, at: Number(mark.dataset.from), box: mark.getBoundingClientRect(),
    }));
    for (const one of marks) {
      for (const other of marks) {
        if (one.at < other.at && other.at - one.at >= apart) {
          found.push([one.id, other.id, one.box.right - other.box.left]);
        }
      }
    }
  }
  return found;
}"""


def state(chart: Locator) -> dict[str, float]:
    return chart.evaluate(STATE)


def opened(page: Page, board: Board, slug: str = RECEIPT) -> Locator:
    visit(page, board.task(slug, "/timeline"), "#tl-card")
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
    assert first["lanes"] >= LONG, (where, first)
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


def test_the_marks_of_a_long_task_stand_apart_on_a_phone(
    board: Board, window: OpenWindow
) -> None:
    chart = opened(window(PHONE, phone=True).pages[0], board)
    pairs = chart.evaluate(PAIRS, APART_MS)
    assert pairs, "the receipt's task has two marks of a lane 10 minutes or more apart"
    assert all(overlap < 0.5 for _, _, overlap in pairs), pairs


def test_a_long_tasks_time_card_scrolls_sideways_on_a_wide_desktop(
    board: Board, window: OpenWindow
) -> None:
    scrolls_sideways(opened(window(DESKTOP).pages[0], board), DESKTOP)


def test_a_short_tasks_time_card_fills_a_wide_card_with_nothing_to_scroll(
    board: Board, window: OpenWindow
) -> None:
    chart = opened(window(DESKTOP).pages[0], board, GIFT)
    expect(chart).not_to_have_attribute("data-js-cut-end", "")
    expect(chart).not_to_have_attribute("data-js-cut-start", "")
    found = state(chart)
    assert found["over"] <= 0, found
    assert found["tall"] <= 0, found
    assert found["lanes"] > LEAST, found
    assert abs(found["plotEnd"] - found["headEnd"]) < 1, found
