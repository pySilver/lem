"""Hold the inner space of the rows and heads of a task's panel, on a computer and at two phone
widths: a closed criterion or decision keeps its number and its text on one line, past the actor's
bar and inside the card's right edge, and an open one wraps its text whole in the same space; a row
of an event keeps its icon, its text and its time on one line; a card's line stands under its title,
at the title's left edge; the line under an artifact starts where the artifact's text starts; and
the count under the files starts where the names of their groups start.

Each rule here was lost once with no check to see it: the rows' summary came with no style in the
rebuild of 2026-11-25, and the sweep of 2026-12-02 removed the rules of the old rows as unused. A
later sweep that removes one of these rules fails a case here."""

from typing import TYPE_CHECKING

from playwright.sync_api import expect

from browser.board_ui import RECEIPT, box, visit
from browser.chromium import DESKTOP

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board

# A computer and the two ends of a phone's width.
SCREENS = (DESKTOP, (375, 812), (430, 932))
# The actor's bar at a row's left edge, and the least space between a text and a bar or an edge.
BAR = 3
SIDE = 8
# Two boxes on one line, or one edge on another: the same to a pixel.
NEAR = 1
# The first and the last box of a line of text, in the coordinates of the page.
TEXT_START = """node => {
  const range = document.createRange();
  range.selectNodeContents(node);
  return range.getClientRects()[0].left;
}"""
CUT = "node => node.scrollWidth > node.clientWidth + 1"
# An ended task whose criterion 1 has a label at the row's right end.
LABELED = "order-date-on-invoice"
ELLIPSIS = "node => getComputedStyle(node).textOverflow === 'ellipsis'"


def opened(window: OpenWindow, screen: tuple[int, int]) -> Page:
    return window(screen, phone=screen != DESKTOP).pages[0]


def inside(part: Locator, card: Locator) -> None:
    """The text `part` starts past the bar of `card` and ends inside its right edge, each by the
    side space."""
    card_x, _, card_w, _ = box(card)
    x, _, w, _ = box(part)
    assert x >= card_x + BAR + SIDE, (x, card_x)
    assert x + w <= card_x + card_w - SIDE + NEAR, (x + w, card_x + card_w)


def one_line(first: Locator, then: Locator) -> None:
    """`then` stands on the first line of `first`, after it."""
    x1, y1, w1, _ = box(first)
    x2, y2, _, _ = box(then)
    assert abs(y1 - y2) <= NEAR * 4, (y1, y2)
    assert x2 >= x1 + w1, (x1 + w1, x2)


def test_a_closed_criterion_or_decision_keeps_its_text_on_one_line_inside_its_card(
    board: Board,
    window: OpenWindow,
) -> None:
    for screen in SCREENS:
        page = opened(window, screen)
        visit(page, board.task(RECEIPT, "/criteria"), "#criteria")
        first = page.locator("#criteria details.dec").first
        expect(first).not_to_have_attribute("open", "")
        number = first.locator("summary > b")
        text = first.locator("summary > .dec-what")
        expect(number).to_have_text("1.")
        one_line(number, text)
        _, _, _, number_h = box(number)
        _, _, _, text_h = box(text)
        assert abs(number_h - text_h) <= NEAR, (screen, number_h, text_h)
        inside(first.locator("summary > :first-child"), first)
        inside(text, first)
        if screen != DESKTOP:
            assert text.evaluate(CUT), screen
        if text.evaluate(CUT):
            assert text.evaluate(ELLIPSIS), screen
        card_x, _, _, _ = box(first)
        lead = box(first.locator("summary > :first-child"))[0] - card_x

        closed = page.locator("#decisions details.dec:not([open])").first
        words = closed.locator("summary > .dec-text")
        expect(words.locator(".dec-what")).to_be_visible()
        inside(words, closed)
        decision_x, _, _, _ = box(closed)
        assert abs(box(words)[0] - decision_x - lead) <= NEAR, (screen, lead)
        who = closed.locator("summary > small")
        one_line(words, who)
        inside(who, closed)
        important = page.locator("#decisions details.dec[open]").first
        whole = important.locator(":scope > summary > .dec-text")
        inside(whole, important)
        _, _, summary_w, _ = box(important.locator(":scope > summary"))
        assert box(whole)[2] >= summary_w * 0.75, (screen, summary_w)

        start, _, _, _ = box(text)
        first.locator(":scope > summary").click()
        expect(first).to_have_attribute("open", "")
        assert not text.evaluate(CUT), screen
        assert abs(box(text)[0] - start) <= NEAR, screen
        inside(text, first)
        if screen != DESKTOP:
            assert box(text)[3] > number_h * 1.5, screen
        inside(first.locator(".dec-body > :first-child"), first)


def test_a_row_of_an_event_keeps_its_icon_its_text_and_its_time_on_one_line(
    board: Board,
    window: OpenWindow,
) -> None:
    places = (
        ("/criteria", "#criteria > .ev"),
        ("/checks", "#checks-card > .ev, #review-card > .ev"),
    )
    for screen in SCREENS:
        page = opened(window, screen)
        for tab, rows in places:
            visit(page, board.task(RECEIPT, tab), "#panel")
            found = page.locator(rows)
            expect(found.first).to_be_visible()
            timed = 0
            for index in range(found.count()):
                row = found.nth(index)
                icon = row.locator(":scope > :nth-child(1)")
                text = row.locator(":scope > :nth-child(2)")
                one_line(icon, text)
                time = row.locator(":scope > time")
                if time.count():
                    timed += 1
                    one_line(text, time)
                    row_x, _, row_w, _ = box(row)
                    time_x, _, time_w, _ = box(time)
                    assert time_x + time_w <= row_x + row_w + NEAR, (screen, tab, index)
            assert timed, (screen, tab)


def test_a_cards_line_stands_under_its_title_and_a_time_keeps_the_far_side(
    board: Board,
    window: OpenWindow,
) -> None:
    for screen in SCREENS:
        page = opened(window, screen)
        for tab, cards in (("/criteria", "#criteria"), ("/checks", "#checks-card")):
            visit(page, board.task(RECEIPT, tab), cards)
            heads = page.locator(".card-head:has(> p)")
            expect(heads.first).to_be_visible()
            for index in range(heads.count()):
                head = heads.nth(index)
                title_x, title_y, _, title_h = box(head.locator("h2"))
                line_x, line_y, _, _ = box(head.locator("p"))
                assert abs(line_x - title_x) <= NEAR, (screen, tab, title_x, line_x)
                assert line_y >= title_y + title_h - NEAR, (screen, tab)
        visit(page, board.task(RECEIPT), "#merge-review")
        head = page.locator("#merge-review .card-head")
        head_x, _, head_w, _ = box(head)
        when_x, _, when_w, _ = box(head.locator(":scope > span"))
        assert abs(when_x + when_w - head_x - head_w) <= NEAR, screen


def test_the_line_under_an_artifact_starts_where_the_artifacts_text_starts(
    board: Board,
    window: OpenWindow,
) -> None:
    for screen in SCREENS:
        page = opened(window, screen)
        visit(page, board.task(RECEIPT, "/artifacts/task.md"), "#arts-view .art-where")
        heading = page.locator("#av-body .md h1")
        expect(heading).to_be_visible()
        where = page.locator("#arts-view .art-where")
        expect(where).to_contain_text("task.md")
        start = where.evaluate(TEXT_START)
        assert abs(start - heading.evaluate(TEXT_START)) <= NEAR, (screen, start)
        view_x, _, view_w, _ = box(page.locator("#arts-view"))
        x, _, w, _ = box(where)
        assert start >= view_x + SIDE and x + w <= view_x + view_w + NEAR, screen


def test_the_count_under_the_files_starts_where_the_names_of_their_groups_start(
    board: Board,
    window: OpenWindow,
) -> None:
    """The owner's picture of 0.4.25 showed "25 documents, read 16:27" left of every name of the
    tree above it; it starts where the names of the groups start, past their chevrons."""
    for screen in SCREENS:
        page = opened(window, screen)
        visit(page, board.task(RECEIPT, "/artifacts"), "#arts-side .art-tally")
        tally = page.locator("#arts-side .art-tally")
        expect(tally).to_be_visible()
        names = page.locator("#arts-side .a-grp > summary .a-group")
        expect(names.first).to_be_visible()
        start = tally.evaluate(TEXT_START)
        for index in range(names.count()):
            name = names.nth(index).evaluate(TEXT_START)
            assert abs(start - name) <= NEAR, (screen, index, start, name)


def test_an_open_criterion_gives_its_text_the_line_and_its_label_goes_under_it(
    board: Board,
    window: OpenWindow,
) -> None:
    """A criterion with a label ("held by its tests"), opened: its number and its text share the
    first line, its text takes the rest of that line, and the label stands under it at the right
    end. On a phone the label beside the text left the text a narrow column."""
    for screen in SCREENS:
        page = opened(window, screen)
        visit(page, board.task(LABELED, "/criteria"), "#criteria")
        first = page.locator("#criteria details.dec").first
        label = first.locator("summary > small")
        expect(label).to_have_text("held by its tests")
        first.locator(":scope > summary").click()
        expect(first).to_have_attribute("open", "")
        number = first.locator("summary > b")
        text = first.locator("summary > .dec-what")
        one_line(number, text)
        _, _, summary_w, _ = box(first.locator(":scope > summary"))
        text_x, text_y, text_w, text_h = box(text)
        assert text_w >= summary_w * 0.6, (screen, text_w, summary_w)
        label_x, label_y, label_w, _ = box(label)
        assert label_y >= text_y + text_h - NEAR, (screen, label_y, text_y + text_h)
        assert abs(label_x + label_w - (text_x + text_w)) <= NEAR, screen
        inside(label, first)
