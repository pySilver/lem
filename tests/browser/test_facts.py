"""A long Careful reason leaves the facts under a task's title and stands on its own line under
them, across their width: the fact says only "Careful yes", and the facts keep one line each, each
value on the line of its label, at a computer's width and at a phone's of 375 px (tasks
long-card-values-sit-well and long-card-values-sit-well-2)."""

import re
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace
from playwright.sync_api import expect

from browser.board_ui import WAIT, box, visit
from browser.chromium import DESKTOP
from fixtures.board.ended import FOOTER
from fixtures.board.moments import NOW, ago
from lem.records.journal.landing import CarefulMissed
from lem.store import tasks

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from browser.conftest import OpenWindow
    from browser.server import Board

SLUG = "check-output-holds-no-secret"
# The reason of the task that showed the defect, five lines inside the facts at a computer's width.
WHY = (
    "tests/__main__.py:run_in_child and tests/conftest.py:isolate set the environment of every "
    "case of the landing's check: a cut of a variable a case reads would skip or change it and "
    "the pull request could still say green"
)
# The phone of the owner's criterion, narrower than the suite's phone.
PHONE = (375, 812)
# The facts that keep one line, at each width: on a phone the key line above the details alone
# links the pull request, so its fact shows no row there.
COMPACT = {
    DESKTOP: ("type", "careful", "branch", "time", "pr"),
    PHONE: ("type", "careful", "time"),
}


def seed(board: Board) -> None:
    """An ended fix of the standard track whose review called it careful, with a long reason."""
    task = replace(
        FOOTER.task,
        slug=SLUG,
        ask="Check output holds no secret",
        branch=f"fix/{SLUG}",
        lead="session",
        criteria=replace(FOOTER.task.criteria, size="full"),
    )
    careful = CarefulMissed(at=ago(33), round=1, why=WHY)
    tasks.create(
        board.state, replace(FOOTER, task=task, journal=(*FOOTER.journal, careful))
    )


def opened(page: Page, screen: tuple[int, int]) -> None:
    """Show the facts as the owner reads them: the panel expanded to the page's width on a
    computer, where they stand in two pairs of columns, and its details unfolded on a phone."""
    if screen == PHONE:
        page.locator("#p-head .p-fold").tap()
    else:
        page.locator("#p-head .p-expand").click()
        expect(page.locator("#stage")).to_have_class(re.compile(r"\bfull\b"))
    expect(page.locator("#p-head .facts")).to_be_visible()


@pytest.mark.parametrize("screen", [DESKTOP, PHONE])
def test_a_long_careful_reason_stands_under_the_compact_facts(
    board: Board, window: OpenWindow, screen: tuple[int, int]
) -> None:
    seed(board)
    page = window(screen, phone=screen == PHONE).pages[0]
    page.set_default_timeout(WAIT)
    page.clock.set_fixed_time(NOW)
    visit(page, board.task(SLUG), "#panel")
    opened(page, screen)
    facts = page.locator("#p-head .facts")
    expect(facts.locator("#fact-type dd")).to_contain_text("fix standard track")
    expect(facts.locator("#fact-careful dd")).to_have_text("yes")
    note = page.locator("#p-head #fact-careful-note")
    expect(note).to_contain_text("tests/conftest.py:isolate set the environment")
    expect(note).to_contain_text("the pull request could still say green")
    line = float(
        facts.locator("#fact-type dt")
        .evaluate("node => getComputedStyle(node).lineHeight")
        .removesuffix("px")
    )
    whole, under = box(facts), box(note)
    assert under[1] >= whole[1] + whole[3], (whole, under)
    assert abs(under[0] - whole[0]) < 2, (whole, under)
    assert under[2] >= whole[2] - 2, (whole, under)
    if screen == DESKTOP:
        type_value = box(facts.locator("#fact-type dd"))
        assert abs(type_value[1] - box(facts.locator("#fact-careful dd"))[1]) < 2
        branch = box(facts.locator("#fact-branch dt"))
        assert branch[1] - (type_value[1] + type_value[3]) < line, (type_value, branch)
    for key in COMPACT[screen]:
        term = box(facts.locator(f"#fact-{key} dt"))
        value = box(facts.locator(f"#fact-{key} dd"))
        assert term[3] < 2 * line, (key, term)
        assert value[3] < 2 * line, (key, value)
        assert abs(value[1] - term[1]) < line / 2, (key, term, value)
