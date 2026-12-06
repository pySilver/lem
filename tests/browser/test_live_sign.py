"""The status bar is one live sign (criteria 4, 5, 6 and 7 of the board's status said once): a
green "live" with its details on hover and on a tap; amber when a missed look starves an open pull
request (no look at it for two look intervals, `app/owner/forge_open.py`); red with the words of what is wrong (a look that
failed, a task's file that does not read, the page's stream lost); and green again once it is
right. The afternoon's board, at three phone widths, a tablet and a computer, in light and dark.

The server's clock stands at the afternoon's minute and the browser's runs on, so each age here
is the server's own difference (12 minutes between its read and its look)."""

import re
import shutil
from itertools import product
from threading import Event
from typing import TYPE_CHECKING

import msgspec
import pytest
from playwright.sync_api import expect

from browser.board_ui import RECEIPT, WAIT, box, in_screen, visit
from browser.chromium import DESKTOP, PHONE
from fixtures.board import make
from fixtures.board.moments import NOW, ago
from lem.app.owner import forge
from lem.board.duties import forge_look
from lem.board.duties.memory import MEMORY
from lem.board.pages import address, observations
from lem.kernel import release
from lem.records.task import Task
from lem.store import tasks

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board
    from lem.board.pages.kept import Kept
    from lem.board.pages.observations import Keeper, Observations
    from lem.board.pages.parts import Drawn
    from lem.board.watched import ViewStamp
    from lem.store.places import Workspace

SCREENS = ((375, 812), PHONE, (430, 932), (820, 1180), DESKTOP)
THEMES = ("light", "dark")
SIGN = "#status .st-live"
DETAILS = "#status .st-details"
# The poll of a page whose stream is down (`POLL_MS` of `stream.js`) and the open after it.
BACK = 30_000
GITHUB = (
    "the board cannot ask GitHub about the open pull requests: `gh` is not signed in to "
    "github.com (`gh auth login` signs it in)"
)
# Whether the element's text is wider or taller than the element shows, that is, cut.
CUT = (
    "part => part.scrollWidth > part.clientWidth + 1 || "
    "part.scrollHeight > part.clientHeight + 1"
)
# A mark on the sign's own node, which a copy of the node does not take (`cloneNode` copies the
# attributes only), and whether the sign of the page still has it.
KEEP = "sign => { sign.lemKept = true }"
KEPT = "sign => sign.lemKept === true"
VIEWS = (
    ("/", "#kanban"),
    ("/waits", "#waits-list"),
    ("/backlog", "#backlog"),
    ("/activity", "#stage"),
)


def opened(
    window: OpenWindow, board: Board, tail: str = "/", ready: str = "#kanban"
) -> Page:
    page = window().pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}{tail}", ready)
    return page


def shows(page: Page, words: str | re.Pattern[str], look: str) -> Locator:
    """The sign says `words` in the look `look`, and is the only text of the status bar but
    its details."""
    sign = page.locator(SIGN)
    expect(sign).to_have_text(words)
    expect(sign).to_have_class(re.compile(rf"\b{look}\b"))
    return sign


def real(board: Board) -> None:
    """The afternoon as a board of real tasks: a board of example tasks asks GitHub nothing."""
    (board.state / "demo").unlink()


def looked(board: Board, minutes: float) -> None:
    """The board's last look at GitHub, `minutes` before the server's minute, which saw the
    afternoon's open pull request, 44 of the receipt's task."""
    at = ago(minutes)
    seen = {RECEIPT: forge.Seen(head="0" * 40, looked=at)}
    look = forge.Look(looked=at, seen=seen)
    (board.state / forge.LOOK).write_bytes(msgspec.json.encode(look))


def test_a_green_live_sign_tells_its_details_on_hover_and_on_a_tap(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 4: a green dot and "live", the details on hover and on a tap, and no count of
    entries anywhere; criterion 6: the same sign on Waits for you, Backlog and Activity."""
    page = opened(window, board)
    sign = shows(page, "live", "ok")
    details = page.locator(DETAILS)
    expect(details).to_be_hidden()
    expect(sign).to_have_attribute(
        "title", re.compile(r"^read the state .+ · example tasks: no forge is asked$")
    )
    task = Task(
        slug="tax-on-shipping",
        ask="Charge the tax",
        opened=NOW,
        since=NOW,
        status="queued",
    )
    tasks.create(board.state, make.record(task, None, ()))
    expect(page.locator("#card-tax-on-shipping")).to_be_visible()
    said = re.compile(
        r"^read the state (just now|\d+s ago) · example tasks: no forge is asked · "
        r"last change (just now|\d+s ago)$"
    )
    expect(sign).to_have_attribute("title", said)
    sign.click()
    expect(details).to_be_visible()
    expect(details).to_have_text(said)
    expect(sign).to_have_attribute("aria-expanded", "true")
    sign.press("Enter")
    expect(details).to_be_hidden()
    assert "entries" not in page.locator("#status").inner_text()
    for tail, ready in VIEWS[1:]:
        visit(page, f"{board.url}{tail}", ready)
        shows(page, "live", "ok")
        expect(page.locator("#status")).to_have_text(
            f"live Lem {release.running()}", use_inner_text=True
        )
        assert "entries" not in page.content()


def test_a_missed_look_at_github_turns_the_sign_amber(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 5, case 1: a pull request is open and its last look is 12 minutes old, past
    two look intervals: amber, "GitHub not checked for 12m", the pull request named on hover;
    a fresh look makes it green."""
    real(board)
    looked(board, 12)
    page = opened(window, board)
    sign = shows(page, "GitHub not checked for 12m", "you")
    expect(sign).to_have_attribute(
        "title",
        re.compile(r"^Pull request 44: The board asks GitHub itself every 3m 00s"),
    )
    expect(sign).to_have_attribute("title", re.compile("looked at GitHub 12m ago"))
    looked(board, 1)
    shows(page, "live", "ok")
    expect(sign).to_have_attribute(
        "title", re.compile("looked at GitHub 1m 0[0-9]s ago")
    )


def test_a_look_written_while_the_stream_opens_still_turns_the_sign_green(
    board: Board, window: OpenWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 5, case 1: the page drew the old look, and the fresh look is written while
    the open of its stream draws the page, before the watch's next tick. The open's draw holds
    the fresh look and the page does not, so the open sends the refresh, and the sign turns
    green. A slow draw under load gave this order, and the sign stayed amber (2026-12-01)."""
    written = Event()
    draw = address.Address.drawn
    held: list[str] = []

    def opening(page: address.Address, stamp: ViewStamp) -> Drawn | None:
        if not held:
            held.append(stamp.version)
            written.wait(WAIT / 1000)
        return draw(page, stamp)

    monkeypatch.setattr(address.Address, "drawn", opening)
    real(board)
    looked(board, 12)
    page = opened(window, board)
    shows(page, "GitHub not checked for 12m", "you")
    looked(board, 1)
    written.set()
    shows(page, "live", "ok")
    assert held


def test_a_problem_the_server_keeps_between_two_ticks_leaves_the_sign_green_again(
    board: Board, window: OpenWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 5, case 2: the server keeps the GitHub line in memory after the page's draw,
    while the open of its stream draws the page, and takes it away again before the watch
    reads the board: the sign turns red in its words, and green again, though no version
    moved. A slow draw and a slow watch under load gave this order, and the sign stayed red
    (2026-12-01)."""
    drawing = Event()
    draw = address.Address.drawn
    held: list[str] = []

    def opening(page: address.Address, stamp: ViewStamp) -> Drawn | None:
        if not held:
            held.append(stamp.version)
            drawing.wait(WAIT / 1000)
        return draw(page, stamp)

    watching = Event()
    watching.set()
    parked = Event()
    read = observations.Observations.read

    def watched(boards: Observations, space: Workspace, keeper: Keeper) -> Kept:
        if not watching.is_set():
            parked.set()
            watching.wait(WAIT / 1000)
        return read(boards, space, keeper)

    monkeypatch.setattr(address.Address, "drawn", opening)
    monkeypatch.setattr(observations.Observations, "read", watched)
    kept = MEMORY.of(board.checkout)
    try:
        page = opened(window, board)
        shows(page, "live", "ok")
        watching.clear()
        assert parked.wait(WAIT / 1000)
        kept.problems[forge_look.PROBLEM] = GITHUB
        drawing.set()
        shows(page, GITHUB, "bad")
        kept.problems.pop(forge_look.PROBLEM, None)
        shows(page, "live", "ok")
    finally:
        kept.problems.pop(forge_look.PROBLEM, None)
        drawing.set()
        watching.set()


def test_a_look_at_github_that_failed_turns_the_sign_red_in_its_own_words(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 5, case 2: the server's line for a look GitHub did not answer, then the
    board's file of its looks that does not read; each red in its own words, and green
    again once the look answers and the file reads. A board of example tasks runs no duty of
    the server, so the line the look's duty keeps stays until the case takes it away."""
    page = opened(window, board)
    shows(page, "live", "ok")
    kept = MEMORY.of(board.checkout)
    kept.problems[forge_look.PROBLEM] = GITHUB
    try:
        sign = shows(page, GITHUB, "bad")
        expect(sign).to_have_attribute("title", re.compile(re.escape(GITHUB)))
    finally:
        kept.problems.pop(forge_look.PROBLEM, None)
    shows(page, "live", "ok")
    (board.state / forge.LOOK).write_text("{not json", encoding="utf-8")
    shows(
        page, re.compile("^Lem could not read the forge facts in .+forge.json"), "bad"
    )
    (board.state / forge.LOOK).unlink()
    shows(page, "live", "ok")


def test_a_task_file_that_does_not_read_turns_the_sign_red_with_the_file_on_hover(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 5, case 3: red, "1 file does not read", the file on hover; green again once
    the file is gone. The push of the new facts leaves the sign the same element: no copy
    takes its place, so its stream is not opened again."""
    page = opened(window, board)
    shows(page, "live", "ok")
    page.locator(SIGN).evaluate(KEEP)
    folder = board.state / "tasks" / "broken-task"
    folder.mkdir()
    (folder / "task.json").write_text("{not json", encoding="utf-8")
    sign = shows(page, "1 file does not read", "bad")
    expect(sign).to_have_attribute(
        "title",
        re.compile(
            r"^Lem omitted .+/broken-task/task\.json: the record does not read\.\n"
        ),
    )
    assert sign.evaluate(KEPT)
    shutil.rmtree(folder)
    shows(page, "live", "ok")
    assert sign.evaluate(KEPT)


def test_a_page_that_lost_its_stream_turns_the_sign_red_and_green_again(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 5, case 4: the page's refresh found no server and no new stream opens: red,
    the stream's own words; green again once the server answers."""
    page = opened(window, board)
    shows(page, "live", "ok")
    gone = re.compile(r"/stream(?:\?|$)|/api/server")
    page.route(gone, lambda route: route.abort())
    page.evaluate("document.dispatchEvent(new Event('lem:refresh-failed'))")
    sign = shows(page, "reconnecting", "bad")
    expect(sign).to_have_attribute(
        "title", re.compile("^lem serve does not answer since ")
    )
    page.unroute(gone)
    expect(sign).to_have_text("live", timeout=BACK)
    expect(sign).to_have_class(re.compile(r"\bok\b"))


def whole(part: Locator) -> None:
    """The part's text is not cut."""
    assert not part.evaluate(CUT), part.inner_text()


def apart(one: Locator, other: Locator) -> None:
    """The two parts do not lie over each other."""
    left, top, width, height = box(one)
    o_left, o_top, o_width, o_height = box(other)
    beside = left + width <= o_left + 1 or o_left + o_width <= left + 1
    above = top + height <= o_top + 1 or o_top + o_height <= top + 1
    assert beside or above, (one, other)


@pytest.mark.parametrize(
    ("screen", "theme"),
    list(product(SCREENS, THEMES)),
    ids=lambda value: value if isinstance(value, str) else "x".join(map(str, value)),
)
def test_the_sign_reads_whole_at_each_width_in_light_and_dark(
    board: Board, window: OpenWindow, screen: tuple[int, int], theme: str
) -> None:
    """Criterion 7: the sign shows in the footer, inside the screen; its details, tapped open,
    and the long words of a failure wrap and are never cut, and nothing lies over another."""
    page = window(screen, phone=screen != DESKTOP, dark=theme == "dark").pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/", "#kanban")
    footer = page.locator("#status")
    sign = shows(page, "live", "ok")
    in_screen(sign, screen)
    whole(sign)
    sign.click()
    details = page.locator(DETAILS)
    expect(details).to_be_visible()
    in_screen(details, screen)
    whole(details)
    apart(sign, details)
    in_screen(footer, screen)
    MEMORY.of(board.checkout).problems[forge_look.PROBLEM] = GITHUB
    try:
        shows(page, GITHUB, "bad")
        in_screen(sign, screen)
        whole(sign)
        whole(details)
        apart(sign, details)
        in_screen(footer, screen)
        dot = "part => getComputedStyle(part, '::before').backgroundColor"
        words = "part => getComputedStyle(part).color"
        red = sign.evaluate(dot)
        assert sign.evaluate(words) != page.locator("#status").evaluate(words)
    finally:
        MEMORY.of(board.checkout).problems.pop(forge_look.PROBLEM, None)
    shows(page, "live", "ok")
    assert sign.evaluate(dot) != red


# The first line of a part's words: its top and its bottom.
FIRST_LINE = """part => {
  const range = document.createRange()
  range.selectNodeContents(part)
  const first = range.getClientRects()[0]
  return [first.top, first.bottom]
}"""
# The right edge of the footer's content: inside its padding.
FOOTER_END = """part => part.getBoundingClientRect().right
  - parseFloat(getComputedStyle(part).paddingRight)"""


def on_the_signs_line(sign: Locator, version: Locator) -> None:
    """The release stands on the first line of the sign's words: its middle lies between that
    line's top and bottom."""
    top, bottom = sign.evaluate(FIRST_LINE)
    _, v_top, _, v_height = box(version)
    assert top <= v_top + v_height / 2 <= bottom, (top, bottom, v_top, v_height)


@pytest.mark.parametrize("screen", SCREENS, ids=lambda value: "x".join(map(str, value)))
def test_the_release_of_lem_stands_at_the_footers_right_end_on_the_signs_line(
    board: Board, window: OpenWindow, screen: tuple[int, int]
) -> None:
    """Task board-quirks-copy-mark-and-spacing, criterion 7: "Lem 0.4.25" stands at the right
    end of the footer, on the line of the live sign, also with the sidebar folded; the sidebar
    names no release."""
    page = window(screen, phone=screen != DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/", "#kanban")
    footer = page.locator("#status")
    sign = shows(page, "live", "ok")
    version = footer.locator(".st-version")
    expect(version).to_have_text(f"Lem {release.running()}")
    expect(page.locator("#side-version")).to_have_count(0)
    folds = (False, True) if screen == DESKTOP else (False,)
    for folded in folds:
        if folded:
            page.locator("#side-fold").click()
            expect(page.locator("#shell.railed")).to_be_visible()
        expect(version).to_be_visible()
        in_screen(version, screen)
        whole(version)
        x, _, width, _ = box(version)
        assert abs(x + width - footer.evaluate(FOOTER_END)) <= 1, (screen, folded)
        on_the_signs_line(sign, version)
        apart(sign, version)


def test_the_release_keeps_the_signs_line_on_a_phone_with_the_details_and_a_long_warning(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 7 at 375 px: the details open take a line of their own under the sign, and a
    long warning wraps inside the sign; the release stays whole on the sign's first line."""
    screen = (375, 812)
    page = window(screen, phone=True).pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/", "#kanban")
    sign = shows(page, "live", "ok")
    sign.click()
    details = page.locator(DETAILS)
    expect(details).to_be_visible()
    version = page.locator("#status .st-version")
    MEMORY.of(board.checkout).problems[forge_look.PROBLEM] = GITHUB
    try:
        shows(page, GITHUB, "bad")
        on_the_signs_line(sign, version)
        whole(version)
        whole(sign)
        in_screen(version, screen)
        apart(sign, version)
        apart(details, version)
        _, s_top, _, s_height = box(sign)
        assert box(details)[1] >= s_top + s_height - 1
    finally:
        MEMORY.of(board.checkout).problems.pop(forge_look.PROBLEM, None)
