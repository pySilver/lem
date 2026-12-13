"""The task panel's tabs in a real browser: the Criteria, and the Checks with the Timeline (BR8
and BR9 of the browser set, docs/plans/2026-12-11-suite-board-in-the-browser.md). The Overview and
the Artifacts keep `tests/browser/test_pictures.py`.

Each case reads the afternoon's records with Lem's own store, opens the panel in Chromium and
checks the tab's main parts by their role or data attribute, never by a sentence or a size. Each
holds behavior the board has already: its proof is a red run of each part, a temporary edit of
the one place that draws it, named in the tester's report.
"""

from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from browser.board_ui import RECEIPT, SETTLED, visit

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from browser.conftest import OpenWindow
    from browser.server import Board

# The one button a criterion or a decision holds: its chart's, which opens the chart large
# (`frame` of `tools/board-kit/charts.js`).
CHART = "[data-action^='chart#']"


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
