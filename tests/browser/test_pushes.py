"""The server pushes only the changed parts of a page to its tab (criterion 3 of
`docs/plans/2026-11-29-board-card-opens-at-once.md`), and a push for another task leaves the open
panel's task and address as they were (the server's part of criterion 6).

The watch reads every branch's tip each second, and the tab's stream sends a Turbo Stream
`replace` with `method="morph"` of each part that changed. The cases assert what shows and that no
other node of the page was made again; the times are the measurement kit's (the plan's decision
"the suite asserts no time")."""

import re
from typing import TYPE_CHECKING
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect

from browser.board_ui import GIFT, ROUNDING, STOCK, WAIT, visit
from browser.test_keys import card, panel
from fakes.repo import run_git

if TYPE_CHECKING:
    from playwright.sync_api import Page, Request

    from browser.conftest import OpenWindow
    from browser.server import Board

ROUNDING_BRANCH = f"feat/{ROUNDING}"
# A property set on a node of the page, which only that node holds: a page loaded again, or a part
# drawn as new nodes, loses it.
MARK = "node => { node.lemMark = 'kept'; }"
MARKED = "node => node.lemMark === 'kept'"


def live(page: Page) -> None:
    expect(page.locator("#status .st-live")).to_contain_text("live", timeout=WAIT)


def commit_on(board: Board, branch: str, message: str) -> str:
    """A commit of its own on `branch`, made from `main` or from the branch's tip."""
    found = run_git(board.checkout, "branch", "--list", branch)
    parent = branch if found else "main"
    tree = run_git(board.checkout, "rev-parse", "main^{tree}")
    made = run_git(board.checkout, "commit-tree", tree, "-p", parent, "-m", message)
    run_git(board.checkout, "branch", "--force", branch, made)
    return made


def page_reads(page: Page, board: Board) -> list[str]:
    """Each request the page makes for a board page of the workspace, but its stream."""
    seen: list[str] = []
    root = urlsplit(board.url).path

    def record(request: Request) -> None:
        address = urlsplit(request.url).path
        if address.startswith(root) and not address.endswith("/stream"):
            seen.append(request.url)

    page.on("request", record)
    return seen


def stream_at(request: Request) -> list[str] | None:
    """The address an open of the page's stream names, None for another request."""
    found = urlsplit(request.url)
    if not found.path.endswith("/stream"):
        return None
    return parse_qs(found.query).get("at", [])


def stream_opens(page: Page) -> list[dict[str, list[str]]]:
    """The query of each open of the page's stream, in order."""
    opens: list[dict[str, list[str]]] = []

    def record(request: Request) -> None:
        if urlsplit(request.url).path.endswith("/stream"):
            opens.append(parse_qs(urlsplit(request.url).query))

    page.on("request", record)
    return opens


def test_a_commit_on_a_branch_reaches_its_card_and_no_other_part_loads_again(
    board: Board, window: OpenWindow
) -> None:
    page = window().pages[0]
    visit(page, f"{board.url}/", "#kanban")
    live(page)
    rounding = card(page, ROUNDING)
    expect(rounding).to_be_visible()
    for node in (card(page, STOCK), page.locator("#kanban"), rounding):
        node.evaluate(MARK)
    reads = page_reads(page, board)
    made = commit_on(board, ROUNDING_BRANCH, "Round the refund half up")
    chip = rounding.locator(".tag", has_text=made[:7])
    expect(chip).to_be_visible(timeout=WAIT)
    expect(chip).to_have_attribute("title", "Round the refund half up")
    expect(chip).to_contain_text(re.compile(rf"{made[:7]} · .*(ago|just now)"))
    for node in (card(page, STOCK), page.locator("#kanban"), rounding):
        assert node.evaluate(MARKED), node
    assert reads == []


def test_a_push_for_another_task_leaves_the_open_panels_task_and_address(
    board: Board, window: OpenWindow
) -> None:
    page = window().pages[0]
    opens = stream_opens(page)
    visit(page, f"{board.url}/", "#kanban")
    live(page)
    address = f"{board.url}/tasks/{GIFT}"
    task = urlsplit(address).path
    with page.expect_request(
        lambda request: stream_at(request) == [task], timeout=WAIT
    ):
        card(page, GIFT).locator(".tc-link").click()
    panel(page, GIFT)
    expect(page).to_have_url(address)
    live(page)
    assert opens[-1]["at"] == [task]
    page.locator("#panel").evaluate(MARK)
    made = commit_on(board, ROUNDING_BRANCH, "Round the refund half even")
    expect(card(page, ROUNDING).locator(".tag", has_text=made[:7])).to_be_visible(
        timeout=WAIT
    )
    panel(page, GIFT)
    expect(page).to_have_url(address)
    expect(page.locator("#ptab-overview")).to_have_attribute("aria-current", "page")
    assert page.locator("#panel").evaluate(MARKED)
