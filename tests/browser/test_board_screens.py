"""The board's main screens in a real browser: the workspaces index, the board with its columns,
and the Waits, Backlog, Activity and Done views (BR1 to BR6 of the browser set,
docs/plans/2026-12-11-suite-board-in-the-browser.md).

Each case writes real records with Lem's own store into the board's temporary home, opens the
page in Chromium and checks the screen's main parts by their role or data attribute, never by a
sentence or a size. Each holds behavior the board has already: its proof is a red run of each
part, a temporary edit of the one place that draws it, named in the tester's report.
"""

import json
import re
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

import msgspec
import pytest
from playwright.sync_api import expect

from browser import chromium
from browser.board_ui import STREAM_WAIT, visit
from fixtures.board import beside, columns, waiting
from fixtures.board.ended import EXPORT, FOOTER, INVOICE
from fixtures.board.make import record
from fixtures.board.moments import HOST, ago, pull
from lem.board import workspaces
from lem.board.views.activity import happenings
from lem.records.landing.record import Landing, Pull
from lem.records.task import Task
from lem.store import tasks
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board
    from lem.records.record import Record

# The criterion's example: a task that moves from one column to the next.
MOVED = "export-notes"
# The threads the case adds to the server's Inbox record, for waits after the first row: the
# refund line's merge, which its review row shares (`inbox_sent.key_of`), and the cart's session.
THREADS = (
    ("merge:refund-line-on-receipt", "refund-line-on-receipt", "msg_02MERGE"),
    ("session:cart-total-after-coupon", "cart-total-after-coupon", "msg_03SESSION"),
)
# The worth whose chip the Backlog case presses.
WORTH = "later"
# The ended tasks the Done case writes, newer than each ended task of the afternoon.
ENDED = 20


@pytest.fixture
def page(window: OpenWindow) -> Page:
    return window().pages[0]


def column(page: Page, key: str) -> Locator:
    """The board's column `key`: its `section`, by the key its fold names."""
    return page.locator(f"section[data-fold-key-param='{key}']")


def live(page: Page) -> None:
    """Wait until the page's stream is open, so that a write after it comes as a push."""
    expect(page.locator("[data-controller~=stream]")).to_have_attribute(
        "data-state", "ok", timeout=STREAM_WAIT
    )


def hrefs(links: Locator) -> list[str]:
    """The address of each link of `links`, in the order of the page."""
    return links.evaluate_all("links => links.map(link => link.getAttribute('href'))")


def test_the_index_lists_each_workspace_once_and_links_to_its_board(
    board: Board, page: Page
) -> None:
    """BR1: each workspace of the home on `/`, once, with the link to its own board."""
    other = board.checkout.parent / "warehouse"
    (other / ".git").mkdir(parents=True)
    (other / ".lem").mkdir()
    workspaces.changed(board.checkout.parent / "lem-home", str(other), add=True)
    own = urlsplit(board.url)
    visit(page, f"{own.scheme}://{own.netloc}/", "main", scripts=False)
    links = page.get_by_role("article").get_by_role("link")
    expected = [f"/{HOST}/{board.checkout.name}/", f"/{HOST}/{other.name}/"]
    assert sorted(hrefs(links)) == sorted(expected)
    links.and_(page.locator(f"[href='{expected[0]}']")).click()
    expect(page.locator("#kanban")).to_be_visible()
    assert urlsplit(page.url).path == expected[0]


def written(board: Board, slug: str, change: Task) -> None:
    """Write the next revision of task `slug` with its task's fields `change` gives."""
    current = board.record(slug)

    def changed(found: Record) -> Record:
        return msgspec.structs.replace(found, task=change)

    tasks.update(board.state, slug, changed, current.revision)


def test_each_card_stands_in_its_column_and_a_write_moves_one_with_its_panel_open(
    board: Board, page: Page
) -> None:
    """BR2 with C194 and X035: each task of the afternoon in its column with its actor's mark;
    a record write moves export-notes from Building to the checks, with no reload, as one card,
    and its open panel stays on it."""
    building = Task(
        slug=MOVED,
        ask="Add the notes to the export",
        opened=ago(30),
        status="building",
        since=ago(20),
    )
    tasks.create(board.state, record(building, None, ()))
    visit(page, board.task(MOVED), "#panel")
    for group in columns.TASKS.columns:
        for card in group.cards:
            shown = column(page, group.key).locator(f"article[data-task='{card.slug}']")
            expect(shown).to_have_attribute("data-actor", card.look)
    expect(column(page, "build").locator(f"[data-task='{MOVED}']")).to_be_visible()
    live(page)
    page.evaluate("window.beforeTheWrite = document")
    ready = msgspec.structs.replace(building, status="ready", since=ago(0))
    written(board, MOVED, ready)
    expect(column(page, "checks").locator(f"[data-task='{MOVED}']")).to_be_visible(
        timeout=STREAM_WAIT
    )
    expect(page.locator(f"#kanban [data-task='{MOVED}']")).to_have_count(1)
    expect(column(page, "build").locator(f"[data-task='{MOVED}']")).to_have_count(0)
    assert page.evaluate("window.beforeTheWrite === document") is True
    expect(page.locator("#panel")).to_have_attribute("data-task", MOVED)
    expect(page.locator(f"[data-task-head='{MOVED}']")).to_be_visible()


# Where the strip of the phone's column pills stands once the next push has been drawn: the
# promise `window.stripAfterPush` gives its scrollLeft at the end of the scroll that push started,
# or after 60 frames when the strip did not move.
STRIP_AFTER_PUSH = """() => {
  const strip = document.getElementById('ktabs')
  window.stripAfterPush = new Promise(done => document.addEventListener('turbo:morph', () => {
    let frames = 0
    let moved = false
    strip.addEventListener('scroll', () => { moved = true }, { once: true })
    strip.addEventListener('scrollend', () => done(strip.scrollLeft), { once: true })
    const tick = () => {
      if (moved) return
      frames += 1
      if (frames > 60) done(strip.scrollLeft)
      else requestAnimationFrame(tick)
    }
    requestAnimationFrame(tick)
  }, { once: true }))
}"""
# The strip and the kanban have stopped: the kanban stands at the column of the pill `key`, and
# the strip shows that pill whole.
SETTLED_AT = """key => {
  const board = document.getElementById('kanban')
  const strip = document.getElementById('ktabs')
  const pill = document.getElementById('ktab-' + key)
  return pill.dataset.jsOn === 'true' && board.scrollLeft % board.clientWidth === 0 &&
    pill.offsetLeft >= strip.scrollLeft &&
    pill.offsetLeft + pill.offsetWidth <= strip.scrollLeft + strip.clientWidth
}"""


def test_a_swipe_of_the_phone_s_pills_stays_through_a_push(
    board: Board, window: OpenWindow
) -> None:
    """On a phone, with the Checks pill selected, the owner swipes the pill strip to its left
    end; a push of the stream leaves the strip there, and a tap on Waits for you there selects
    that column."""
    building = Task(
        slug=MOVED,
        ask="Add the notes to the export",
        opened=ago(30),
        status="building",
        since=ago(20),
    )
    tasks.create(board.state, record(building, None, ()))
    page = window(chromium.PHONE, phone=True).pages[0]
    visit(page, board.url, "#ktabs")
    live(page)
    page.locator("#ktab-checks").tap()
    page.wait_for_function(SETTLED_AT, arg="checks")
    page.locator("#ktabs").evaluate(
        "strip => strip.scrollTo({ left: 0, behavior: 'instant' })"
    )
    page.wait_for_function("document.getElementById('ktabs').scrollLeft === 0")
    page.evaluate(STRIP_AFTER_PUSH)
    written(
        board, MOVED, msgspec.structs.replace(building, status="ready", since=ago(0))
    )
    expect(column(page, "checks").locator(f"[data-task='{MOVED}']")).to_be_attached(
        timeout=STREAM_WAIT
    )
    assert page.evaluate("window.stripAfterPush") == 0
    page.locator("#ktab-you").tap()
    page.wait_for_function(SETTLED_AT, arg="you")


def threaded(board: Board) -> None:
    """Add a thread of the Inbox for waits after the first row to the server's record."""
    path = board.state / "inbox.json"
    held = json.loads(path.read_text("utf-8"))
    for key, slug, thread in THREADS:
        held["entries"].append(
            {
                "wait": {"key": key, "task": slug, "kind": key.split(":")[0]},
                "key": key,
                "sent": {"message_id": thread, "thread_id": thread},
            }
        )
    path.write_text(json.dumps(held), "utf-8")


def test_each_wait_shows_once_with_its_session_and_its_inbox_thread(
    board: Board, page: Page
) -> None:
    """BR3: each wait of the afternoon is one row, and every row links its task's session
    and, when the Inbox holds its thread, that thread."""
    threaded(board)
    visit(page, f"{board.url}/waits", "#waits-list")
    rows = page.locator("#waits-list").get_by_role("article", include_hidden=True)
    waits = [wait for stack in waiting.WAITS.stacks for wait in stack.waits]
    expect(rows).to_have_count(len(waits))
    threads = {slug: thread for _, slug, thread in THREADS}
    threads[beside.INBOX_KEY.split(":")[1]] = beside.INBOX_MESSAGE
    base = urlsplit(board.url).path
    for wait in waits:
        row = rows.and_(page.locator(f"[id='{wait.id}']"))
        expect(row).to_have_count(1)
        slug = row.get_attribute("data-task")
        assert slug is not None
        session = row.locator("[data-agterm-to-param]")
        expect(session).to_have_attribute(
            "data-agterm-to-param", f"{base}/tasks/{slug}/session"
        )
        inbox = row.get_by_role("link", include_hidden=True).and_(
            page.locator("[href*='#thread=']")
        )
        if slug in threads:
            expect(inbox).to_have_attribute(
                "href", re.compile(f"#thread={threads[slug]}$")
            )
        else:
            expect(inbox).to_have_count(0)


def chip_of(page: Page) -> Locator:
    return page.locator(
        f"[data-backlog-target=chip][data-key=worth][data-value='{WORTH}']"
    )


def folds(page: Page) -> dict[str, bool]:
    """Whether each group of the backlog is open, by its key."""
    return page.locator("[data-backlog-target=group]").evaluate_all(
        "groups => Object.fromEntries(groups.map(group => [group.dataset.key, group.open]))"
    )


def test_a_worth_s_chip_hides_the_other_items_and_a_second_press_shows_them_again(
    board: Board, page: Page
) -> None:
    """BR4: the items of the workspace's backlog show; a press of a worth's chip turns it on,
    puts it into the address and hides every item of another worth; a second press turns it
    off, takes it out and shows the items again, each group folded as it was."""
    visit(page, f"{board.url}/backlog", "#backlog")
    items = page.locator("[data-backlog-target=item]")
    filed = sorted((board.checkout / "docs/backlog").glob("*.md"))
    reviewed = sorted((board.state / "backlog").glob("*.md"))
    expect(items).to_have_count(len(filed) + len(reviewed))
    for path in filed:
        expect(items.and_(page.locator(f"[id='item-{path.stem}']"))).to_have_count(1)
    before = folds(page)
    chip_of(page).click()
    expect(chip_of(page)).to_have_attribute("aria-current", "true")
    expect(page).to_have_url(re.compile(f"[?&]worth={WORTH}"))
    for item in items.all():
        if item.get_attribute("data-worth") == WORTH:
            expect(item).to_be_visible()
        else:
            expect(item).to_have_attribute("data-js-out", "")
            expect(item).to_be_hidden()
    chip_of(page).click()
    expect(chip_of(page)).not_to_have_attribute("aria-current", "true")
    expect(page).not_to_have_url(re.compile("worth="))
    expect(page.locator("[data-backlog-target=item][data-js-out]")).to_have_count(0)
    assert folds(page) == before
    for key, opened in before.items():
        if opened:
            group = page.locator(f"[data-backlog-target=group][data-key='{key}']")
            for item in group.locator("[data-backlog-target=item]").all():
                expect(item).to_be_visible()


def test_the_activity_shows_each_happening_of_each_task_linked_to_its_task(
    board: Board, page: Page, tmp_path: Path
) -> None:
    """BR5: the Activity's feed holds a row for each thing that happened to each task of the
    afternoon, each linked to its task."""
    counted = {
        seen.record.task.slug: len(happenings.of(seen))
        for seen in world(tmp_path / "counted").tasks
    }
    visit(page, f"{board.url}/activity", "#activity")
    entries = page.locator("#events [data-event]")
    expect(entries).to_have_count(sum(counted.values()))
    linked = entries.evaluate_all(
        "rows => rows.map(row => row.querySelector('a[href]')?.getAttribute('href') ?? '')"
    )
    named = [re.search(r"/tasks/([a-z0-9-]+)/", href) for href in linked]
    found: dict[str, int] = {}
    for each in named:
        assert each is not None, linked
        found[each[1]] = found.get(each[1], 0) + 1
    assert found == {slug: count for slug, count in counted.items() if count}


def ended(number: int) -> Record:
    """An ended task of the Done case, ended `number` minutes before now: a merged one with
    its pull request for an odd number, a dropped one for an even."""
    merged = number % 2 == 1
    slug = f"ended-task-{number:02d}"
    task = Task(
        slug=slug,
        ask=f"Ended task {number}",
        opened=ago(number + 30),
        status="landed" if merged else "dropped",
        since=ago(number),
    )
    landing = Landing(
        phase="ended",
        pull=Pull(number=100 + number, url=pull(100 + number), title=slug),
    )
    return record(task, landing if merged else None, ())


def test_done_shows_the_newest_ended_tasks_as_cards_and_its_view_the_older_ones(
    board: Board, page: Page
) -> None:
    """BR6: of 23 ended tasks the Done column shows the 20 newest, the newest first, and the
    Done view the three older ones, the newest of them first, each merged one with the link to
    its pull request."""
    for number in range(1, ENDED + 1):
        tasks.create(board.state, ended(number))
    visit(page, f"{board.url}/", "#kanban")
    cards = column(page, "done").locator("article[data-task]")
    expect(cards).to_have_count(ENDED)
    shown = cards.evaluate_all("cards => cards.map(card => card.dataset.task)")
    assert shown == [ended(number).task.slug for number in range(1, ENDED + 1)]
    visit(page, f"{board.url}/done", "#older")
    rows = page.locator("#older").get_by_role("article")
    older = (FOOTER, INVOICE, EXPORT)
    expect(rows).to_have_count(len(older))
    slugs = rows.evaluate_all("rows => rows.map(row => row.dataset.task)")
    assert slugs == [each.task.slug for each in older]
    for each in older:
        merged = each.landing.pull if each.landing else None
        if merged is None:
            continue
        row = rows.and_(page.locator(f"[data-task='{each.task.slug}']"))
        assert merged.url in hrefs(row.get_by_role("link"))
