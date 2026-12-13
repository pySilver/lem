"""The task panel's tabs in a real browser: the Criteria, the Checks with the Timeline, and the
Artifacts with one file (BR8 to BR10 of the browser set,
docs/plans/2026-12-11-suite-board-in-the-browser.md). The Overview keeps
`tests/browser/test_pictures.py`.

Each case reads the afternoon's records with Lem's own store, opens the panel in Chromium and
checks the tab's main parts by their role or data attribute, never by a sentence or a size. Each
holds behavior the board has already: its proof is a red run of each part, a temporary edit of
the one place that draws it, named in the tester's report.
"""

from typing import TYPE_CHECKING
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from browser.board_ui import GIFT, RECEIPT, SETTLED, visit
from fixtures.board import beside
from lem.store import places

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from browser.conftest import OpenWindow
    from browser.server import Board

# The one button a criterion or a decision holds: its chart's, which opens the chart large
# (`frame` of `tools/board-kit/charts.js`).
CHART = "[data-action^='chart#']"
# The file of the Artifacts case: raw HTML in a task's Markdown, which the page shows as text.
NOTES = "notes.md"
SAMPLES = (
    "<script>window.ranScript = 1</script>",
    '<img src="no-such-picture.png" onerror="window.ranImage = 1" alt="sample">',
    '<a href="javascript:window.ranLink = 1">sample</a>',
)
# The map of the refund line's Artifacts tab, in its order (`board/views/artifacts/front.py`):
# its request, its report, its pair of pictures, its pull request text and its merge review.
MAP = (
    "task.md",
    "report.md",
    "media/receipt-before.png",
    "media/receipt-after.png",
    "pr.md",
    "merge-review.md",
)
# The addresses of the links a locator finds, in the page's order.
HREFS = "links => links.map(link => link.getAttribute('href'))"


@pytest.fixture
def page(window: OpenWindow) -> Page:
    return window().pages[0]


def test_the_criteria_show_each_criterion_and_its_approval_and_no_act(
    board: Board, page: Page
) -> None:
    """BR8: the Criteria tab shows each criterion of the record and its approval, and holds no
    form and no button but the button of a chart that opens it large."""
    criteria = board.record(RECEIPT).task.criteria
    assert criteria.criteria and criteria.approvals
    visit(page, board.task(RECEIPT, "/criteria"), "#tb-criteria")
    tab = page.locator("#tb-criteria")
    expect(tab.locator("#criteria [data-state]")).to_have_count(len(criteria.criteria))
    expect(tab.locator("[data-approved]")).to_have_attribute(
        "data-approved", criteria.approvals[-1].by
    )
    page.wait_for_function(SETTLED)
    expect(tab.locator("form")).to_have_count(0)
    acts = tab.get_by_role("button", include_hidden=True)
    expect(acts.and_(page.locator(f":not({CHART})"))).to_have_count(0)


def test_the_checks_show_each_command_with_its_outcome_and_the_timeline_its_time(
    board: Board, page: Page
) -> None:
    """BR9: the Checks tab shows each command of the record's run with its outcome, and the
    Timeline tab the time card from the records."""
    landing = board.record(RECEIPT).landing
    assert landing is not None and landing.checked is not None
    outcomes = landing.checked.outcomes
    assert outcomes
    visit(page, board.task(RECEIPT, "/checks"), "#tb-checks")
    commands = page.locator("#tb-checks [data-command]")
    expect(commands).to_have_count(len(outcomes))
    for outcome in outcomes:
        row = commands.and_(page.locator(f"[data-command='{outcome.command}']"))
        expect(row.locator("[data-outcome]")).to_have_count(1)
    visit(page, board.task(RECEIPT, "/timeline"), "#tb-timeline")
    card = page.locator("#tb-timeline [data-time-card]")
    expect(card).to_be_visible()
    expect(card.locator("#tt [data-from]").first).to_be_attached()


def test_the_artifacts_map_each_file_and_show_its_raw_html_as_text(
    board: Board, page: Page
) -> None:
    """BR10 with X097: the Artifacts tab opens on the map of the files a person reads, in its
    order, with the merge review beside it and every other file in the fold "All files",
    closed. A task with no file for the map shows the line in the map's place and no file
    beside it, and its fold, opened, lists each file of the task once. A Markdown file of the
    fold with a script, an image with an error handler and a link with a script address opens
    with the fold open and its link marked, and shows each as text: none of them is an
    element, and none runs."""
    tab = page.locator("#tb-artifacts")
    fold = tab.locator("[data-all-files]")
    visit(page, board.task(RECEIPT, "/artifacts"), "#tb-artifacts #a-map")
    base = urlsplit(board.task(RECEIPT, "/artifacts")).path
    mapped = tab.locator("#a-map").get_by_role("link").evaluate_all(HREFS)
    assert mapped == [f"{base}/{name}/" for name in MAP]
    expect(tab.locator("[data-file]")).to_have_attribute("data-file", "merge-review.md")
    expect(fold).to_be_visible()
    assert fold.evaluate("fold => fold.open") is False
    folder = places.task_folder(board.state, GIFT)
    (folder / NOTES).write_text("# Samples\n\n" + "\n\n".join(SAMPLES) + "\n", "utf-8")
    visit(page, board.task(GIFT, "/artifacts"), "#tb-artifacts #a-nothing")
    expect(tab.locator("#a-map, [data-file]")).to_have_count(0)
    names = [name for slug, name, _ in beside.FILES if slug == GIFT]
    expect(fold.locator(":scope > summary em")).to_have_text(str(len(names) + 1))
    fold.locator(":scope > summary").click()
    files = fold.get_by_role("link")
    expect(files).to_have_count(len(names) + 1)
    base = urlsplit(board.task(GIFT, "/artifacts")).path
    shown = files.evaluate_all(HREFS)
    assert sorted(shown) == sorted(f"{base}/{name}/" for name in (*names, NOTES))
    notes = fold.locator(f"[href='{base}/{NOTES}/']")
    notes.click()
    body = tab.locator(f"[data-file='{NOTES}']")
    for sample in SAMPLES:
        expect(body).to_contain_text(sample)
    found = body.locator("script, img, [onerror], a[href^='javascript:']")
    expect(found).to_have_count(0)
    assert page.evaluate("window.ranImage") is None
    assert fold.evaluate("fold => fold.open") is True
    expect(notes).to_have_attribute("aria-current", "page")
