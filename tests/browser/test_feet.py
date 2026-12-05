"""Hold the inner space of the feet of the sidebar and of a column, on a computer and at two phone
widths: the machine's box and the release of Lem stand where the rows of the views stand, and
their words start where a view's icon starts; in the rail the arrow stands on the axis of the
icons above it; and the way to the older tasks at Done's foot, and the way back on their page, are
quiet rows: dim words after the clock, no underline, in the accent under the pointer, the first
with a card's edges and its words where a card's words start.

The foot kept its own side space (12 px and 20 px, not the views' 8 px and 16 px), and the way to
the older tasks had no rule: the browser drew it as a link, blue and underlined. A later change
that loses one of these rules fails a case here."""

import re
from datetime import timedelta
from typing import TYPE_CHECKING

import httpx
import pytest
from playwright.sync_api import expect

from browser.board_ui import box, visit
from browser.chromium import DESKTOP
from fakes.peers import answered
from fixtures.board import make
from fixtures.board.moments import HOST, NOW, WORKSPACE
from lem.addons.peers import registry, routes, table
from lem.board.views import kanban_order
from lem.records.task import Task
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board

# A computer and the two ends of a phone's width.
SCREENS = (DESKTOP, (375, 812), (430, 932))
PHONES = SCREENS[1:]
# One edge on another: the same to a pixel.
NEAR = 1
PEER = "desk"
# More ended tasks than Done shows as cards, so that its foot links to the older ones.
OLDER = 2
# The left edge of the first box of a text, in the coordinates of the page.
TEXT_START = """node => {
  const range = document.createRange();
  range.selectNodeContents(node);
  return range.getClientRects()[0].left;
}"""
# The right edge of a box's content: inside its border and its padding.
CONTENT_END = """node => {
  const style = getComputedStyle(node);
  return node.getBoundingClientRect().right - parseFloat(style.paddingRight)
    - parseFloat(style.borderRightWidth);
}"""
# The sidebar at the left edge of the page, with no move under way.
STILL = """() => {
  const side = document.querySelector('#side');
  return side.getAnimations().length === 0 && side.getBoundingClientRect().left === 0;
}"""
# The color that a value of the palette (`--dim`, `--accent-ink`) gives a text on this page.
PAINTED = """name => {
  const probe = document.createElement('i');
  probe.style.color = `var(${name})`;
  document.body.append(probe);
  const color = getComputedStyle(probe).color;
  probe.remove();
  return color;
}"""


@pytest.fixture
def joined_board(
    board: Board, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Board:
    """The board of this Mac, joined to `desk`, so that its foot shows the machine's box."""
    home = tmp_path / "lem-home"
    table.change(home, PEER, 19047)

    async def address(host: str, port: int) -> str:
        return f"https://{host}.test.invalid:{port}"

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/workspaces"
        return httpx.Response(200, json=[{"name": WORKSPACE}])

    peers = registry.Registry(
        home=home, own=HOST, address=address, transport=httpx.MockTransport(answer)
    )
    answered(peers)
    monkeypatch.setattr(routes, "peers", lambda request: peers)
    return board


def opened(window: OpenWindow, screen: tuple[int, int]) -> Page:
    return window(screen, phone=screen != DESKTOP).pages[0]


def drawer(page: Page) -> None:
    page.locator('[data-action="drawer#open"]').click()
    expect(page.locator("#shell")).to_have_attribute("data-js-drawer", "")
    still(page)


def still(page: Page) -> None:
    """The sidebar stands still at the left edge: a drawer that slides in is measured once it
    is in."""
    page.wait_for_function(STILL)


def same(first: float, then: float, where: object) -> None:
    assert abs(first - then) <= NEAR, (first, then, where)


def center(part: Locator) -> float:
    x, _, width, _ = box(part)
    return x + width / 2


def test_the_sidebars_foot_stands_where_the_rows_of_the_views_stand(
    joined_board: Board, window: OpenWindow
) -> None:
    for screen in SCREENS:
        page = opened(window, screen)
        visit(page, f"{joined_board.url}/", "#kanban")
        if screen != DESKTOP:
            drawer(page)
        row = page.locator("#views .vbtn").first
        icon = row.locator("svg.ic")
        row_x, _, row_w, _ = box(row)
        icon_x, _, _, _ = box(icon)
        words_end = row.evaluate(CONTENT_END)
        machine = page.locator("#ws-switcher summary")
        expect(machine.locator(".ws-host")).to_have_text(HOST)
        same(box(machine)[0], row_x, (screen, "the machine's box"))
        last = page.locator("#side-foot > :visible").last
        last_x, _, last_w, _ = box(last)
        same(last_x + last_w, row_x + row_w, (screen, "the foot's right edge"))
        for words in (".ws-host", ".ws-name"):
            start = machine.locator(words).evaluate(TEXT_START)
            same(start, icon_x, (screen, words))
        version = page.locator("#side-version")
        expect(version).to_be_in_viewport()
        same(version.evaluate(TEXT_START), icon_x, (screen, "the release"))
        same(version.evaluate(CONTENT_END), words_end, (screen, "the release's end"))


def test_the_rails_arrow_stands_on_the_axis_of_its_icons(
    joined_board: Board, window: OpenWindow
) -> None:
    """Plan decision 1: the rail shows only the arrow of the foot, on its icons' axis; a phone
    keeps the rail a wider window folded, in its drawer."""
    page = opened(window, DESKTOP)
    visit(page, f"{joined_board.url}/", "#kanban")
    page.locator("#side-fold").click()
    expect(page.locator("#shell")).to_have_class(re.compile(r"\brailed\b"))
    for screen in SCREENS:
        page.set_viewport_size({"width": screen[0], "height": screen[1]})
        if screen != DESKTOP and not page.locator("#shell[data-js-drawer]").count():
            drawer(page)
        still(page)
        icons = page.locator("#rail .rbtn svg.ic")
        expect(icons.first).to_be_visible()
        axis = center(icons.first)
        for index in range(icons.count()):
            same(center(icons.nth(index)), axis, (screen, index))
        arrow = page.locator("#side-fold svg.ic")
        expect(arrow).to_be_visible()
        same(center(arrow), axis, (screen, "the arrow"))
        expect(page.locator("#ws-switcher")).to_be_hidden()
        expect(page.locator("#side-version")).to_be_hidden()


def ended(board: Board) -> None:
    """More ended tasks than Done shows as cards."""
    for number in range(kanban_order.SHOWN + OLDER):
        task = Task(
            slug=f"ended-task-{number:02d}",
            ask=f"An ended task, number {number}",
            opened=NOW - timedelta(days=3),
            since=NOW - timedelta(days=2, minutes=number),
            status="landed",
        )
        tasks.create(board.state, make.record(task, None, ()))


def quiet(page: Page, link: Locator) -> None:
    """`link` is a quiet row: the clock, dim words with no underline, the accent under the
    pointer."""
    expect(link.locator(":scope > svg.ic use")).to_have_attribute("href", "#i-clock")
    expect(link).to_have_css("text-decoration-line", "none")
    expect(link).to_have_css("color", page.evaluate(PAINTED, "--dim"))
    link.hover()
    expect(link).to_have_css("color", page.evaluate(PAINTED, "--accent-ink"))
    page.mouse.move(0, 0)


def test_dones_way_to_the_older_tasks_is_a_quiet_row_with_a_cards_edges(
    board: Board, window: OpenWindow
) -> None:
    ended(board)
    for screen in SCREENS:
        page = opened(window, screen)
        visit(page, f"{board.url}/", "#kanban")
        if screen != DESKTOP:
            page.locator("#ktab-done").click()
        link = page.locator("#col-done .older-row")
        expect(link).to_have_text(re.compile(r"^\d+ older$"))
        link.scroll_into_view_if_needed()
        card = page.locator("#col-done .tc").last
        card_x, _, card_w, _ = box(card)
        link_x, _, link_w, _ = box(link)
        same(link_x, card_x, (screen, "the left edge"))
        same(link_x + link_w, card_x + card_w, (screen, "the right edge"))
        words = card.locator(".tc-title").evaluate(TEXT_START)
        same(box(link.locator(":scope > svg.ic"))[0], words, (screen, "the clock"))
        quiet(page, link)


def test_the_way_back_from_the_older_tasks_is_the_same_quiet_row(
    board: Board, window: OpenWindow
) -> None:
    """Plan decision 5: the way back takes the clock too, and it keeps the far side of the
    card's head (decision 2), inside the card's side space."""
    ended(board)
    for screen in SCREENS:
        page = opened(window, screen)
        visit(page, f"{board.url}/done", "#older")
        link = page.locator("#older .older-back")
        expect(link).to_have_text(re.compile(r" in Done$"))
        same(
            box(link)[0] + box(link)[2],
            page.locator("#older").evaluate(CONTENT_END),
            screen,
        )
        quiet(page, link)
