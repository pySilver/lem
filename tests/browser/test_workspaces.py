"""The page of every workspace, one of the board's ten main screens, with a joined machine that
does not answer (criterion 4 of `docs/plans/2026-12-10-unreachable-board-card-queue-count.md`,
decision 11): at the phone widths 375, 390 and 430, at a tablet's 768 and at a desktop's 1280,
the name and the path of each workspace take whole lines, never a column a few letters wide
beside a long stats line.

The page already holds each whole name and path when its layout breaks them one letter per line,
so only a measure of the laid-out page tells the two apart: a name or a path is as wide as its
text on one line, or at least half its row. The joined machines are two peers of the board's
own table whose last answers are set and never asked again: silvers-mac-mini last answered 34
hours ago and answers 502 now, and build-box answers, with a stats line that ends in a long
problem. The browser's clock stands at the board's minute, so the age reads as the board drew it.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from browser.board_ui import visit
from browser.server import serve
from fixtures.board.moments import HOST, NOW
from lem.addons.peers import registry
from lem.addons.peers.look import Peer, Seen
from lem.records.workspace import Row

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from browser.conftest import OpenWindow
    from browser.server import Board

DOWN = "silvers-mac-mini"
UP = "build-box"
PORT = 4537
WIDTHS = (375, 390, 430, 768, 1280)
HEIGHT = 900
SILENT = f"{DOWN} does not answer · last answer 34h 00m ago"
# What httpx says of a 502, kept in the row's old key `said`; the page never shows it.
BAD_GATEWAY = (
    f"Server error '502 Bad Gateway' for url 'https://{DOWN}.example.ts.net:{PORT}"
    "/api/workspaces'\nFor more information check: "
    "https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/502"
)
TRIAL = Row(
    name="two-mac-trial",
    path="/private/tmp/lem-two-mac/two-mac-trial",
    host=DOWN,
    url=f"/{DOWN}/two-mac-trial/",
    waits=0,
    building=1,
    queued=0,
    checks=0,
    running=1,
)
SCRATCH = Row(
    name="lem-scratch",
    path="/Users/demo/Projects/sandbox/lem-scratch",
    host=UP,
    url=f"/{UP}/lem-scratch/",
    waits=3,
    building=2,
    queued=1,
    checks=1,
    running=3,
    problem="the task folder .lem/state/tasks/gift-note-in-export does not read:"
    " task.json is not valid JSON",
)
# Each name and path of the page: its width, the width of its text on one line, the width
# inside its row, and how many lines it takes.
MEASURE = """() => [...document.querySelectorAll('.workspace')].flatMap(row => {
  const style = getComputedStyle(row)
  const inner = row.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight)
  return [...row.querySelectorAll(':scope > a, :scope > b, :scope > small')].map(part => {
    const copy = part.cloneNode(true)
    copy.style.cssText = 'position: absolute; visibility: hidden; white-space: nowrap; width: auto'
    row.append(copy)
    const natural = copy.getBoundingClientRect().width
    copy.remove()
    const range = document.createRange()
    range.selectNodeContents(part)
    const lines = new Set([...range.getClientRects()].map(line => Math.round(line.top))).size
    return { text: part.textContent, width: part.getBoundingClientRect().width, natural, inner, lines }
  })
})"""


def milliseconds(hours: float) -> int:
    """The moment `hours` before the board's minute, as a peer's answer keeps it."""
    return int((NOW - timedelta(hours=hours)).timestamp() * 1000)


def peers() -> dict[str, Peer]:
    """The two joined machines, with their last answers, which no look replaces."""
    down = Seen(
        reachable=False, rows=(TRIAL,), answered=milliseconds(34), said=BAD_GATEWAY
    )
    up = Seen(reachable=True, rows=(SCRATCH,), answered=milliseconds(0))
    never = float("inf")
    return {
        DOWN: Peer(DOWN, PORT, seen=down, tried=never),
        UP: Peer(UP, PORT, seen=up, tried=never),
    }


@pytest.fixture
def joined(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Board]:
    """The board of the afternoon, with its peer table naming the two machines, which the
    board reads at its next request."""
    known = peers()
    monkeypatch.setattr(registry, "kept", lambda old, name, port: known[name])
    with serve(tmp_path, monkeypatch) as running:
        table = tmp_path / "lem-home" / "machine.toml"
        table.write_text(f"[peers]\n{DOWN} = {PORT}\n{UP} = {PORT}\n")
        yield running


@pytest.mark.parametrize("width", WIDTHS)
def test_criterion_4_each_name_and_path_takes_whole_lines_with_a_machine_down(
    joined: Board, window: OpenWindow, width: int
) -> None:
    context = window((width, HEIGHT), phone=width < 700)
    page = context.pages[0]
    page.clock.set_fixed_time(NOW)
    visit(
        page,
        joined.url.removesuffix(f"/{HOST}/{joined.checkout.name}") + "/",
        ".workspace-list",
    )
    parts = page.evaluate(MEASURE)
    texts = [part["text"] for part in parts]
    assert TRIAL.name in texts and TRIAL.path in texts and SCRATCH.name in texts, texts
    squeezed = [
        part
        for part in parts
        if part["width"] + 1 < min(part["natural"], part["inner"] / 2)
    ]
    assert not squeezed, (width, squeezed)
    trial = [part for part in parts if part["text"] in {TRIAL.name, TRIAL.path}]
    assert [part["lines"] for part in trial] == [1, 1], (width, trial)
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    expect(page.locator(".machine", has_text=DOWN)).to_contain_text(SILENT)
