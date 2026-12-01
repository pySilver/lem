"""Read the actual question pages delivered by the board: the board shows a card of a task's
session to read, takes no choice and no words, sends nothing, and says where the owner answers
it."""

import re
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace
from playwright.sync_api import expect

from browser.board_ui import ROUNDING, STREAM_WAIT, box, posts, visit
from browser.chromium import DESKTOP, PHONE
from browser.test_close_refresh import count_on, counts, live, server_count
from browser.test_keys import seed
from fixtures.board.working import CARD, CARD_PROMPT
from lem.app.asking import ends, form, saved
from lem.app.sessions import log
from lem.cli.ask import catalog, html, preferences, spec
from lem.records.questions import Answer
from lem.store import places, tasks

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from browser.conftest import OpenWindow
    from browser.server import Board
    from lem.cli.ask.spec import Spec

TEMPLATES = (
    "architecture",
    "checklist",
    "confirm",
    "design-tokens",
    "layouts",
    "pick",
    "stats",
    "text",
    "tradeoffs",
    "tune",
)
READY = ".hd-foot"
WHERE = (
    "Answer this card in the task’s session at the Mac, or in its thread in your Inbox."
)
# The page of a card as Lem 0.4.6 saved it, built by the sources of the tag v0.4.6.
OLD_CARD = Path(__file__).parents[1] / "fixtures" / "board" / "card-of-lem-0.4.6.html"
# The card's own line on the board, under which the panel says where he answers.
TO_READ = "The board shows this card to read: the line under it says where you answer."
TAKEN = "Only the total was taken in the session"
PREVIEW = "Preview mode (no agterm bridge)"


def folder(board: Board) -> Path:
    return places.task_folder(board.state, ROUNDING)


def kept(board: Board, page: str, asked: Spec, base: Path) -> bytes:
    task = folder(board)
    session = log.newest_open(log.read(task))
    assert session is not None
    preferences.apply(asked, preferences.defaults())
    rendered = html.build(asked, base)
    saved.keep(task, form.metadata(asked, page, session.session), rendered)
    return rendered


def template(board: Board, name: str) -> tuple[str, bytes, Spec]:
    path = catalog.folder("templates") / f"{name}.json"
    asked, base = spec.load(str(path))
    page = f"browser-{name}"
    return page, kept(board, page, asked, base), asked


def open_card(page: Page, board: Board, key: str) -> None:
    visit(page, board.task(ROUNDING, f"/cards/{key}/"), READY, scripts=False)


def show_rounding(board: Board) -> None:
    before = board.record(ROUNDING)
    tasks.update(
        board.state,
        ROUNDING,
        lambda older: replace(
            older,
            task=replace(
                older.task,
                questions=tuple(
                    asked
                    for asked in older.task.questions
                    if not (
                        asked.topic == "card" and asked.id.rsplit(":", 1)[-1] == CARD
                    )
                ),
            ),
        ),
        before.revision,
    )
    asked: Spec = {
        "prompt": CARD_PROMPT,
        "options": [
            {"id": "line", "label": "Each line"},
            {"id": "total", "label": "Only the total"},
        ],
    }
    kept(board, CARD, asked, board.checkout)


def answered_in_the_session(board: Board) -> None:
    """The owner answers the rounding card at the Mac: the session puts his answer on record,
    as `lem ask` does (`cli/ask/card_wait.py`)."""
    task = folder(board)
    asked = saved.question(task, CARD)
    assert asked is not None and asked.answer is None
    made = Answer(
        option="answered",
        label="Only the total",
        source="session",
        at=ends.time_of_answer(),
    )
    picked = {"selected": ["total"], "labels": ["Only the total"]}
    won, _ = ends.finish(
        task, asked, made, {"status": "answered", "answers": {"answer": picked}}
    )
    assert won


def opened_card(board: Board, window: OpenWindow, *, phone: bool) -> Page:
    """A board with the rounding card open in its task's frame, from its row of what waits: at
    the Mac the row's verb goes to the task's session, so the task's link opens the card."""
    page = window(PHONE if phone else DESKTOP, phone=phone).pages[0]
    visit(page, f"{board.url}/waits", "#waits-list")
    live(page)
    link = page.locator(f"#wait-card-{CARD} .wr-task")
    if phone:
        link.tap()
    else:
        link.click()
    expect(page.locator("#card-step iframe")).to_be_visible()
    return page


def test_waits_opens_the_phone_card_to_read_and_it_takes_no_choice_and_sends_nothing(
    board: Board,
    window: OpenWindow,
) -> None:
    show_rounding(board)
    page = window(PHONE, phone=True).pages[0]
    visit(page, f"{board.url}/waits", "#waits-list")
    sent = posts(page)
    row = page.locator(f"#wait-card-{CARD}")
    expect(row).to_contain_text(CARD_PROMPT)
    row.locator(".wr-task").tap()
    step = page.locator("#card-step")
    iframe = step.locator("iframe")
    expect(iframe).to_be_visible()
    # The card's page reads in the panel, as wide as the phone at most; no sheet holds it.
    left, _, width, _ = box(iframe)
    assert 0 <= left < left + width <= PHONE[0] + 1
    expect(step.locator(".cf-foot")).to_contain_text(WHERE)
    card = iframe.content_frame
    expect(card.get_by_text("Each line", exact=True)).to_be_visible()
    expect(card.get_by_text("Only the total", exact=True)).to_be_visible()
    expect(card.locator(".hd-keys")).to_be_hidden()
    expect(
        card.get_by_role("button", name="Discuss in chat", include_hidden=True)
    ).to_have_count(0)
    expect(card.locator(".hd-foot button:visible")).to_have_count(0)
    expect(card.locator(".hd-foot")).to_contain_text(TO_READ)
    option = card.locator(".hd-q.cur .hd-opt").filter(has_text="Only the total")
    option.locator(".hd-label").tap()
    expect(option).not_to_have_class(re.compile(r"\bon\b"))
    expect(card.locator(".hd-q.cur textarea")).not_to_be_editable()
    assert not sent
    asked = saved.question(folder(board), CARD)
    assert asked is not None and asked.answer is None
    expect(row).to_have_count(1)
    shown = page.request.get(board.task(ROUNDING, f"/cards/{CARD}/"))
    assert shown.ok
    assert "connect-src 'none'" in shown.headers["content-security-policy"]


# Counts each load of a card's frame, the first one too, in the page's own window.
FRAME_LOADS = """() => {
  window.cardLoads = 0
  document.addEventListener('load', event => {
    if (event.target.localName === 'iframe') window.cardLoads++
  }, true)
}"""


def test_a_card_that_lem_0_4_6_saved_shows_no_submit_and_sends_nothing(
    board: Board, window: OpenWindow
) -> None:
    """The page of a card as Lem 0.4.6 saved it, with its own runtime whose Submit posts to the
    board: the board serves it with this Lem's runtime, which shows no Submit and posts
    nothing."""
    task = folder(board)
    session = log.newest_open(log.read(task))
    assert session is not None
    asked: Spec = {
        "prompt": "Keep the empty cell?",
        "options": ["Keep", "Write a dash"],
    }
    saved.keep(
        task, form.metadata(asked, "p-046", session.session), OLD_CARD.read_bytes()
    )
    page = window(PHONE, phone=True).pages[0]
    sent = posts(page)
    open_card(page, board, "p-046")
    expect(page.get_by_text("Keep", exact=True)).to_be_visible()
    expect(page.locator(".hd-foot button:visible")).to_have_count(0)
    expect(page.locator(".hd-foot")).to_contain_text(TO_READ)
    page.get_by_text("Keep", exact=True).tap()
    page.get_by_text("Keep", exact=True).dblclick()
    expect(page.locator(".hd-q.cur .hd-opt.on")).to_have_count(0)
    assert not sent


@pytest.mark.parametrize("phone", (True, False), ids=("phone", "desktop"))
def test_an_open_card_keeps_its_frame_through_refreshes(
    board: Board, window: OpenWindow, *, phone: bool
) -> None:
    show_rounding(board)
    page = window(PHONE if phone else DESKTOP, phone=phone).pages[0]
    visit(page, f"{board.url}/waits", "#waits-list")
    live(page)
    page.evaluate(FRAME_LOADS)
    link = page.locator(f"#wait-card-{CARD} .wr-task")
    if phone:
        link.tap()
    else:
        link.click()
    card = page.locator("#card-step iframe").content_frame
    expect(card.get_by_text("Only the total", exact=True)).to_be_visible()
    before = count_on(page)
    for step in range(3):
        seed(board, f"a-wait-while-i-read-{step}", "A new interview", waits=True)
        counts(page, before + step + 1)
    assert page.evaluate("window.cardLoads") == 1
    expect(card.get_by_text("Only the total", exact=True)).to_be_visible()


def test_an_answer_in_the_session_replaces_the_open_card_on_every_board(
    board: Board, window: OpenWindow
) -> None:
    show_rounding(board)
    phone = opened_card(board, window, phone=True)
    desktop = opened_card(board, window, phone=False)
    answered_in_the_session(board)
    for page in (phone, desktop):
        expect(page.locator("#card-step")).to_contain_text(TAKEN, timeout=STREAM_WAIT)
        expect(page.locator("#card-step iframe")).to_have_count(0)
    before = server_count(desktop, board)
    counts(desktop, before)
    seed(board, "a-wait-after-the-answer", "A new interview", waits=True)
    counts(desktop, before + 1)
    expect(desktop.locator("#card-step")).to_contain_text(TAKEN)
    expect(desktop.locator("#card-step iframe")).to_have_count(0)


def answered_off_the_board(board: Board, window: OpenWindow, *, dark: bool) -> Page:
    """The tune card's page from its file, off the board, where it takes an answer: with no
    agterm bridge it shows the answer in its preview line, as each answer's line is drawn."""
    _, rendered, _ = template(board, "tune")
    tune = folder(board) / "tune.html"
    tune.write_bytes(rendered)
    page = window(DESKTOP, phone=False, dark=dark).pages[0]
    page.goto(tune.as_uri())
    page.locator(".hd-label").filter(has_text="Soft").click()
    page.locator(".hd-foot button.primary").click()
    expect(page.locator(".hd-done")).to_contain_text(PREVIEW)
    return page


def test_the_line_after_an_answer_has_a_background_of_its_own(
    board: Board, window: OpenWindow
) -> None:
    page = answered_off_the_board(board, window, dark=False)
    drawn = page.locator(".hd-done").evaluate(
        "line => getComputedStyle(line).backgroundColor"
    )
    assert drawn not in {"rgba(0, 0, 0, 0)", "transparent"}, drawn


# The line's background, painted on a canvas of one pixel: its red, green, blue and alpha.
PAINTED = """line => {
  const pixel = document.createElement('canvas').getContext('2d')
  pixel.fillStyle = getComputedStyle(line).backgroundColor
  pixel.fillRect(0, 0, 1, 1)
  return Array.from(pixel.getImageData(0, 0, 1, 1).data)
}"""


@pytest.mark.parametrize("dark", (False, True), ids=("light", "dark"))
def test_the_line_after_an_answer_takes_the_page_s_ground_in_light_and_dark(
    board: Board, window: OpenWindow, *, dark: bool
) -> None:
    page = answered_off_the_board(board, window, dark=dark)
    red, green, blue, alpha = page.locator(".hd-done").evaluate(PAINTED)
    assert alpha > 200, alpha
    assert (red + green + blue < 3 * 128) is dark, (red, green, blue)


LAYOUT = """() => {
  const screen = document.documentElement.clientWidth
  const shown = n => n.getClientRects().length && getComputedStyle(n).visibility !== 'hidden'
  const elements = [...document.querySelectorAll('.hd *')].filter(shown)
  const sideScroll = n => {
    for (let up = n.parentElement; up; up = up.parentElement) {
      if (['auto', 'scroll'].includes(getComputedStyle(up).overflowX)) return true
    }
    return false
  }
  const over = elements.filter(n => {
    if ((n.ownerSVGElement && n.tagName.toLowerCase() !== 'svg') || sideScroll(n)) return false
    const bounds = n.getBoundingClientRect()
    return bounds.right > screen + 0.5 || bounds.left < -0.5
  })
  const clipped = elements.filter(n => (
    (['hidden', 'clip'].includes(getComputedStyle(n).overflowX) || n.matches('.hd-code')) &&
    n.scrollWidth > n.clientWidth + 1
  ))
  const fonts = [...document.querySelectorAll('.hd-q.cur svg')].filter(svg => (
    shown(svg) && !svg.closest('.hd-prev') && svg.viewBox.baseVal.width
  )).flatMap(svg => {
    const scale = svg.getBoundingClientRect().width / svg.viewBox.baseVal.width
    return [...svg.querySelectorAll('text, foreignObject span, foreignObject p')]
      .filter(n => n.textContent.trim() && shown(n))
      .map(n => scale * parseFloat(getComputedStyle(n).fontSize))
  })
  const describe = n => n.tagName + '.' + (n.getAttribute('class') || '')
  return {wide: document.documentElement.scrollWidth > screen, over: over.map(describe),
          clipped: clipped.map(describe), fonts}
}"""

TAPS = """.hd-q.cur .hd-opt:visible, .hd-q.cur .hd-toggle:visible,
.hd-q.cur .hd-ctl input:visible, .hd-q.cur .hd-seg button:visible,
.hd-q.cur .hd-ctl-r:visible, .hd-q.cur textarea:visible, .hd-q.cur .hd-replay:visible,
.hd-tab:visible, .hd-foot .hd-btn:visible"""


def check_layout(page: Page) -> None:
    page.wait_for_function("""[...document.querySelectorAll('.hd-q.cur .hd-mermaid')]
      .every(block => block.querySelector('svg') || block.classList.contains('err'))""")
    expect(page.locator(".hd-q.cur .hd-mermaid.err")).to_have_count(0)
    measured = page.evaluate(LAYOUT)
    assert not measured["wide"] and not measured["over"] and not measured["clipped"], (
        measured
    )
    assert all(round(font, 1) >= 10 for font in measured["fonts"]), measured
    expect(
        page.locator(".hd-keys:visible, .hd-tabkey:visible, .hd-btn kbd:visible")
    ).to_have_count(0)
    expect(page.get_by_role("button", name="Discuss in chat")).to_have_count(0)
    controls = page.locator(TAPS)
    assert controls.count()
    for control in controls.all():
        info = control.evaluate("""async n => {
          n.scrollIntoView({block: 'center', inline: 'center', behavior: 'instant'})
          await new Promise(requestAnimationFrame)
          const {left, top, width, height} = n.getBoundingClientRect()
          const target = document.elementFromPoint(left + width / 2, top + height / 2)
          return [Math.round(width), Math.round(height), !!target && (n.contains(target) || target.contains(n)),
                  n.className, target?.className]
        }""")
        assert info[0] >= 24 and info[1] >= 24 and info[2], info


def tap_options(page: Page, question: Spec) -> None:
    """Each option shows its label, and a tap or a double tap on it changes no choice: the
    board takes none. Two taps of the case at one place of the screen are a double tap too."""
    choices = page.locator(".hd-q.cur .hd-opts > .hd-opt")
    options = question.get("options", [])
    assert isinstance(options, list)
    labels = [
        option if isinstance(option, str) else option.get("label") or option["id"]
        for option in options
    ]
    expect(choices).to_have_count(len(labels))
    assert (
        choices.locator(".hd-label").evaluate_all("""nodes => nodes.map(node => {
      const label = node.cloneNode(true)
      label.querySelectorAll('.hd-key, .hd-badge, .hd-tag').forEach(part => part.remove())
      return label.textContent.trim()
    })""")
        == labels
    )
    for option in choices.all():
        before = option.get_attribute("class")
        option.locator(".hd-label").tap()
        expect(option).to_have_attribute("class", before or "")
        option.locator(".hd-label").dblclick()
        expect(option).to_have_attribute("class", before or "")


def test_every_shipped_card_layout_fits_the_phone_to_read_and_the_file_keeps_desktop_keys(
    board: Board,
    window: OpenWindow,
    tmp_path: Path,
    subtests: pytest.Subtests,
) -> None:
    assert (
        tuple(path.stem for path in sorted(catalog.folder("templates").glob("*.json")))
        == TEMPLATES
    )
    phone = window(PHONE, phone=True).pages[0]
    for name in TEMPLATES:
        with subtests.test(card=name):
            page_id, rendered, asked = template(board, name)
            open_card(phone, board, page_id)
            tabs = phone.locator(".hd-tab")
            questions = asked.get("questions", [asked])
            assert isinstance(questions, list)
            has_tabs = len(questions) > 1
            expect(tabs).to_have_count(len(questions) if has_tabs else 0)
            expect(phone.locator(".hd-foot")).to_contain_text(TO_READ)
            sends = phone.locator(".hd-foot button:visible")
            if has_tabs:
                expect(sends).to_have_text(["Next question"])
                expect(tabs.locator(".h")).to_have_text(
                    [q.get("header") or q["prompt"] for q in questions]
                )
            else:
                expect(sends).to_have_count(0)
            for index, question in enumerate(questions):
                if has_tabs:
                    tabs.nth(index).tap()
                    expect(tabs.nth(index)).to_have_class(re.compile(r"\bcur\b"))
                expect(phone.locator(".hd-q.cur .hd-prompt")).to_have_text(
                    question["prompt"]
                )
                check_layout(phone)
                tap_options(phone, question)
            if name == "pick":
                pick = tmp_path / "pick.html"
                pick.write_bytes(rendered)
                desktop = window().pages[0]
                desktop.goto(pick.as_uri())
                expect(desktop.locator(".hd-keys")).to_be_visible()
                expect(
                    desktop.get_by_role("button", name="Discuss in chat")
                ).to_be_visible()
