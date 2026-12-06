"""Hold one rule over every view of the board, on a computer and at two phone widths: no text
touches the edge of its box. A box is a part the eye reads as one: a card, a row, a list item, a
column, a tile with a background, a border or a colored bar at its edge, or a column whose line is
drawn by its neighbor. Each line of text keeps at least 4 px between its left and right ends and
the box's edges, inside the box's border and its bar.

The rows of a task's criteria and decisions lost their inner space in two steps, until their text
stood on the actor's bar and ran under the card's right edge, with no check to see it (`test_panel_rows.py`
holds those rows' own shape). This case walks every view with every fold open, so a later change
that takes a box's inner space away fails here, wherever the box is."""

from datetime import timedelta
from typing import TYPE_CHECKING

import httpx
import pytest
from playwright.sync_api import expect

from browser.board_ui import RECEIPT, visit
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

    from playwright.sync_api import Page

    from browser.conftest import OpenWindow
    from browser.server import Board

TOUCHES = """
([min, sideways]) => {
  // Half a pixel of slack: a layout on a fractional scale rounds an edge by that much.
  const SLACK = 0.5;
  const px = (value) => parseFloat(value) || 0;
  const clear = (color) => !color || color === 'transparent' || /rgba\\([^)]*,\\s*0\\)$/.test(color);
  const painted = (color) => !clear(color);
  const boxes = new Map();

  // The inset of a colored bar at each side: a box-shadow drawn inside the box at its edge.
  function bars(style) {
    const found = { left: 0, right: 0, ring: false };
    if (style.boxShadow === 'none') return found;
    for (const shadow of style.boxShadow.split(/,(?![^(]*\\))/)) {
      const color = (shadow.match(/rgba?\\([^)]*\\)/) || ['transparent'])[0];
      if (clear(color)) continue;
      const [x = 0, , , spread = 0] = (shadow.replace(color, '').match(/-?[\\d.]+px/g) || []).map(px);
      if (!/inset/.test(shadow)) {
        found.ring = true;
      } else if (x > 0) {
        found.left = Math.max(found.left, x + spread);
      } else if (x < 0) {
        found.right = Math.max(found.right, spread - x);
      } else if (spread > 0) {
        found.left = Math.max(found.left, spread);
        found.right = Math.max(found.right, spread);
      }
    }
    return found;
  }

  // A line at the `side` of `node` that its neighbor on that side draws (a column beside a list).
  function neighbor(node, rect, side) {
    const other = side === 'left' ? node.previousElementSibling : node.nextElementSibling;
    if (!other) return false;
    const style = getComputedStyle(other);
    const near = side === 'left' ? 'Right' : 'Left';
    if (px(style[`border${near}Width`]) <= 0 || clear(style[`border${near}Color`])) return false;
    const edge = other.getBoundingClientRect()[side === 'left' ? 'right' : 'left'];
    return Math.abs(edge - rect[side]) <= 1;
  }

  // What `node` draws at each side: null for a side with no edge, or how far inside its outer
  // edge its border and its bar end.
  function edges(node) {
    if (boxes.has(node)) return boxes.get(node);
    const style = getComputedStyle(node);
    const found = { left: null, right: null };
    if (style.display !== 'contents') {
      const rect = node.getBoundingClientRect();
      const bar = bars(style);
      const filled = painted(style.backgroundColor) || style.backgroundImage !== 'none' || bar.ring;
      for (const side of ['left', 'right']) {
        const name = side === 'left' ? 'Left' : 'Right';
        const border = painted(style[`border${name}Color`]) ? px(style[`border${name}Width`]) : 0;
        if (filled || border > 0 || bar[side] > 0 || neighbor(node, rect, side)) {
          found[side] = border + bar[side];
        }
      }
    }
    boxes.set(node, found);
    return found;
  }

  // The part of a line of text that shows: a box that clips or scrolls cuts it at its edge, and a
  // cut with "…" ends at the content edge of the part that cuts it.
  function shown(line, from, upto) {
    const seen = { left: line.left, right: line.right, top: line.top, bottom: line.bottom };
    for (let node = from; node; node = node.parentElement) {
      const style = getComputedStyle(node);
      if (style.overflowX !== 'visible' || style.overflowY !== 'visible') {
        const rect = node.getBoundingClientRect();
        seen.top = Math.max(seen.top, rect.top);
        seen.bottom = Math.min(seen.bottom, rect.bottom);
        const cut = style.textOverflow === 'ellipsis';
        for (const side of ['left', 'right']) {
          const inner = side === 'left'
            ? rect.left + px(style.borderLeftWidth)
            : rect.right - px(style.borderRightWidth);
          const out = side === 'left' ? seen.left < inner - SLACK : seen.right > inner + SLACK;
          if (!out) continue;
          if (cut) {
            seen[side] = side === 'left' ? inner + px(style.paddingLeft) : inner - px(style.paddingRight);
          } else {
            seen[side] = inner;
          }
        }
      }
      if (node === upto) break;
    }
    return seen;
  }

  // The piece of an inline box on the line of `line`, and whether it is its first or last: a
  // broken inline box keeps its side space at its start and its end only.
  function piece(node, line) {
    const style = getComputedStyle(node);
    if (style.display !== 'inline') return { rect: node.getBoundingClientRect(), first: true, last: true };
    const pieces = [...node.getClientRects()];
    const middle = (line.top + line.bottom) / 2;
    const index = pieces.findIndex((part) => part.top <= middle && middle <= part.bottom
      && part.left <= line.right && line.left <= part.right);
    if (index < 0) return null;
    return { rect: pieces[index], first: index === 0, last: index === pieces.length - 1 };
  }

  function described(node) {
    const parts = [];
    for (let at = node; at && at !== document.body && parts.length < 4; at = at.parentElement) {
      const id = at.id ? `#${at.id}` : '';
      const cls = typeof at.className === 'string' && at.className.trim()
        ? '.' + at.className.trim().split(/\\s+/).join('.') : '';
      parts.unshift(`${at.tagName.toLowerCase()}${id}${cls}`);
    }
    return parts.join(' > ');
  }

  const faults = new Map();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let text = walker.nextNode(); text; text = walker.nextNode()) {
    const holder = text.parentElement;
    // A drawing places its own words inside its own shapes, which are no boxes of the page.
    if (!holder || !text.data.trim() || holder.closest('svg, script, style, template')) continue;
    const look = getComputedStyle(holder);
    if (look.visibility !== 'visible' || px(look.opacity) === 0) continue;
    // A part made to scroll sideways that holds more than it shows runs its text under its edges
    // on purpose: a tab, a column or a cell past the edge is a scroll away.
    let strip = holder.closest(sideways);
    while (strip && strip.scrollWidth <= strip.clientWidth + 1) strip = strip.parentElement?.closest(sideways);
    if (strip) continue;
    const range = document.createRange();
    range.selectNodeContents(text);
    for (const line of range.getClientRects()) {
      if (line.width < 1 || line.height < 1) continue;
      for (const side of ['left', 'right']) {
        let box = holder;
        while (box && edges(box)[side] === null) box = box.parentElement;
        if (!box) continue;
        const part = piece(box, line);
        if (!part || (side === 'left' && !part.first) || (side === 'right' && !part.last)) continue;
        const seen = shown(line, holder, box);
        if (seen.bottom - seen.top < 1 || seen.right - seen.left < 1) continue;
        const inset = edges(box)[side];
        const gap = side === 'left'
          ? seen.left - (part.rect.left + inset)
          : part.rect.right - inset - seen.right;
        if (gap >= min - SLACK) continue;
        const key = `${described(holder)} | ${side} | ${described(box)}`;
        const before = faults.get(key);
        if (!before || gap < before.gap) {
          faults.set(key, { text: text.data.trim().slice(0, 60), side, gap: Math.round(gap * 10) / 10, at: described(holder), box: described(box) });
        }
      }
    }
  }
  return [...faults.values()];
}
"""

# A computer and the two ends of a phone's width.
SCREENS = (DESKTOP, (375, 812), (430, 932))
# The least space between a line of text and the edge of its box, inside its border and its bar.
SIDE = 4
# The parts made to scroll sideways, whose text goes on under their edge on purpose: the columns,
# the tabs, a table, a chart, a block of code and a backlog item's path.
SIDEWAYS = ".kanban, .ktabs, .ptabs, .tbl, .md table, .chart-svg, pre, .bl-path"
# Every fold of the page open, so that the check reaches what a fold holds; the machine's menu
# opens alone, as it covers the foot of the sidebar.
UNFOLDED = """() => {
  document.querySelectorAll('details:not(.ws)').forEach((fold) => { fold.open = true; });
}"""
PEER = "desk"
# More ended tasks than Done shows as cards, so that its foot links to the older ones.
OLDER = 2
TABS = ("", "/criteria", "/checks", "/timeline", "/artifacts")


@pytest.fixture
def joined_board(
    board: Board, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Board:
    """The board of this Mac joined to `desk`, so that its foot shows the machine's box and its
    menu, with more ended tasks than Done shows, so that the page of the older tasks has rows."""
    home = tmp_path / "lem-home"
    table.change(home, PEER, 19057)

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
    for number in range(kanban_order.SHOWN + OLDER):
        task = Task(
            slug=f"ended-task-{number:02d}",
            ask=f"An ended task, number {number}",
            opened=NOW - timedelta(days=3),
            since=NOW - timedelta(days=2, minutes=number),
            status="landed",
        )
        tasks.create(board.state, make.record(task, None, ()))
    return board


def touches(page: Page, where: str) -> list[str]:
    """Each line of text on the page that stands too near the edge of its box, with the place."""
    page.evaluate(UNFOLDED)
    found = page.evaluate(TOUCHES, [SIDE, SIDEWAYS])
    return [
        f"{where}: {fault['side']} {fault['gap']} px, {fault['text']!r} in {fault['at']} "
        f"(box {fault['box']})"
        for fault in found
    ]


def drawer(page: Page) -> None:
    page.locator('[data-action="drawer#open"]').click()
    expect(page.locator("#shell")).to_have_attribute("data-js-drawer", "")
    page.wait_for_function(
        "() => document.querySelector('#side').getAnimations().length === 0"
    )


def views(page: Page, board: Board, screen: tuple[int, int]) -> list[str]:
    """The views of the sidebar, the page of the older tasks, the sidebar (a drawer on a phone)
    and the machine's menu."""
    faults: list[str] = []
    for view in ("/", "/waits", "/backlog", "/activity", "/done"):
        visit(page, f"{board.url}{view}")
        faults += touches(page, f"{screen} {view}")
    visit(page, f"{board.url}/", "#kanban")
    if screen != DESKTOP:
        drawer(page)
    page.locator("#ws-switcher summary").click()
    expect(page.locator("#ws-switcher .ws-menu")).to_be_visible()
    return faults + touches(page, f"{screen} the machine's menu")


def test_no_text_touches_the_edge_of_its_box_on_any_view(
    joined_board: Board, window: OpenWindow
) -> None:
    faults: list[str] = []
    for screen in SCREENS:
        page = window(screen, phone=screen != DESKTOP).pages[0]
        faults += views(page, joined_board, screen)
        got = page.goto(joined_board.url.split(f"/{HOST}/")[0] + "/")
        assert got is not None and got.ok
        faults += touches(page, f"{screen} the workspaces")
    assert not faults, "\n".join(faults)


def test_no_text_touches_the_edge_of_its_box_on_any_tab_of_a_task(
    joined_board: Board, window: OpenWindow
) -> None:
    faults: list[str] = []
    for screen in SCREENS:
        page = window(screen, phone=screen != DESKTOP).pages[0]
        visit(page, f"{joined_board.url}/", "#kanban")
        slugs = page.eval_on_selector_all(
            ".tc:not([data-task^=ended-task]) .tc-link",
            "links => links.map((link) => link.closest('.tc').dataset.task)",
        )
        for slug in slugs:
            for tab in TABS:
                visit(page, joined_board.task(slug, tab))
                faults += touches(page, f"{screen} {slug}{tab}")
        visit(page, joined_board.task(RECEIPT, "/artifacts/task.md"))
        faults += touches(page, f"{screen} {RECEIPT}/artifacts/task.md")
    assert not faults, "\n".join(faults)
