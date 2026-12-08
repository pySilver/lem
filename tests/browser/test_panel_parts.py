"""Read the parts of a task's panel that change with the screen: the header a phone folds, which
follows the task when GitHub closes its pull request, and a change of the criteria and a
before-and-after pair of wide pictures, each side by side on a computer and one under the other on
a phone, each picture opened large over the same page by a click; the icon of green or not green
level with the first line of its words, and the plain links of the panel's cards in the board's
own link look, each whole in its card on a phone and on a computer."""

import struct
import zlib
from io import BytesIO
from typing import TYPE_CHECKING

import msgspec
from PIL import Image
from playwright.sync_api import expect

from browser.board_ui import RECEIPT, STOCK, STREAM_WAIT, box, visit
from browser.chromium import DESKTOP, PHONE
from fakes.repo import git_env, run_git
from fixtures.board import columns, frame, panel
from fixtures.board.moments import NOW
from fixtures.board.receipt import SLUG
from fixtures.board.shown import document, since, task
from fixtures.board.waiting import reasons
from lem.adapters.git_cli import GitCli
from lem.board.duties import context, forge
from lem.board.duties.memory import MEMORY
from lem.board.inputs.page import Page as Drawn
from lem.board.inputs.parts import Link
from lem.board.inputs.task.cards import Breaker, Verdict
from lem.board.inputs.task.checks import Checks
from lem.board.inputs.task.decisions import Criteria, Decision, Part
from lem.board.inputs.task.overview import Overview, Pruned, Put, Went
from lem.board.inputs.task.panel import Panel
from lem.board.inputs.task.timeline import Timeline
from lem.board.inputs.ways import Way
from lem.board.pages.render import section
from lem.board.views.panel.verdict import ALERT, GREEN, not_green
from lem.ports.forge_facts import Pull
from lem.store import places

if TYPE_CHECKING:
    import pytest
    from playwright.sync_api import Locator
    from playwright.sync_api import Page as PlaywrightPage

    from browser.conftest import OpenWindow
    from browser.server import Board

APPROVAL = "#approve-criteria"
# The before-and-after pair `media/form-before.png` and `media/form-after.png` in "What we are
# building".
PAIR = "#shots-form"
# A picture opened large over the board (PhotoSwipe, controllers/pictures.js).
LARGE = "#pictures-large .pswp"
NOT_YET = "green or not green comes with the proposal, after the checks and the review"


def test_the_phone_folds_the_header_and_a_closed_pull_request_drops_the_task(
    board: Board,
    window: OpenWindow,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    phone = window(PHONE, phone=True).pages[0]
    visit(phone, board.task(RECEIPT), "#panel")
    head = phone.locator("#p-head")
    expect(head.locator(".p-fold")).to_have_attribute("aria-expanded", "false")
    expect(head.locator("#p-more")).to_be_hidden()
    head.locator(".p-fold").tap()
    expect(head.locator("#p-more")).to_be_visible()

    before = board.record(RECEIPT)
    landing = before.landing
    assert landing is not None and landing.pull is not None
    assert landing.proposed is not None and before.task.branch
    pull = landing.pull
    board.forge.pulls[pull.number] = Pull(
        number=pull.number,
        url=pull.url,
        title=pull.title,
        state="closed",
        head=landing.proposed.tip,
        head_ref=before.task.branch,
        base="main",
    )
    place = places.workspace(board.checkout)
    duty = context.Duty(
        name=board.checkout.name,
        here=context.bound(place, git_env(), board.checkout.parent / "lem-home"),
        now=NOW,
        kept=MEMORY.of(board.checkout),
    )
    origin = board.checkout.parent / "origin.git"
    run_git(board.checkout, "init", "--quiet", "--bare", str(origin))
    run_git(board.checkout, "remote", "add", "origin", str(origin))
    run_git(board.checkout, "push", "--quiet", "origin", "main")
    monkeypatch.setattr(
        GitCli, "origin_url", lambda *_: "https://github.com/acme/shop.git"
    )
    forge.tick(duty)
    assert board.record(RECEIPT).task.status == "dropped", duty.kept.problems
    expect(phone.locator("#p-head .pill")).to_contain_text(
        "Dropped", timeout=STREAM_WAIT
    )


def test_changed_criteria_stack_on_a_phone_and_sit_side_by_side_on_desktop(
    board: Board,
    window: OpenWindow,
) -> None:
    for screen in (PHONE, (1440, 900)):
        phone = screen == PHONE
        page = window(screen, phone=phone).pages[0]
        visit(page, board.task(STOCK, "/criteria"), APPROVAL)
        found = page.locator(APPROVAL)
        pairs = found.locator(".cf-pair.cf-changed > section")
        expect(pairs.get_by_role("heading", level=3)).to_have_text(
            ["Before · criterion 1", "Now · criterion 1"]
        )
        expect(pairs.first).to_contain_text('says "3 left"')
        expect(pairs.last).to_contain_text('says "Only 1 left"')
        x1, y1, w1, h1 = box(pairs.first)
        x2, y2, w2, _ = box(pairs.last)
        if phone:
            assert abs(x1 - x2) <= 1
            assert y2 >= y1 + h1 - 1
        else:
            assert abs(y1 - y2) <= 1
            assert x2 >= x1 + w1 - 1
        assert x1 >= 0 and x2 + w2 <= screen[0] + 1
        assert found.evaluate("card => card.scrollWidth <= card.clientWidth + 1")


def wide_picture() -> bytes:
    """A PNG of 1440 by 900 pixels, the width of a builder's screenshot of a computer."""
    width, height = DESKTOP
    rows = (b"\x00" + b"\xe8\xe8\xee" * width) * height
    head = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"".join(
        (
            b"\x89PNG\r\n\x1a\n",
            chunk(b"IHDR", head),
            chunk(b"IDAT", zlib.compress(rows)),
            chunk(b"IEND", b""),
        )
    )


def chunk(kind: bytes, data: bytes) -> bytes:
    """One chunk of a PNG: its length, its kind, its data and their checksum."""
    checksum = struct.pack(">I", zlib.crc32(kind + data))
    return struct.pack(">I", len(data)) + kind + data + checksum


def test_a_pair_of_wide_pictures_sits_side_by_side_in_its_card_and_fits_a_phone(
    board: Board,
    window: OpenWindow,
) -> None:
    media = board.state / "tasks" / RECEIPT / "media"
    for side in ("before", "after"):
        (media / f"form-{side}.png").write_bytes(wide_picture())
    for screen in (PHONE, DESKTOP):
        phone = screen == PHONE
        context = window(screen, phone=phone)
        page = context.pages[0]
        visit(page, board.task(RECEIPT), PAIR)
        shot = page.locator(PAIR)
        links = shot.get_by_role("link")
        expect(links).to_have_count(2)
        shot.scroll_into_view_if_needed()
        page.wait_for_function(
            f"() => [...document.querySelectorAll('{PAIR} img')]"
            ".every(img => img.complete && img.naturalWidth === 1440)"
        )
        card_x, _, card_w, _ = box(page.locator("#building"))
        pictures = [box(shot.locator("img").nth(index)) for index in range(2)]
        for x, _, w, _ in pictures:
            assert x >= card_x and x + w <= card_x + card_w + 1, (screen, pictures)
        (x1, y1, w1, h1), (x2, y2, w2, _) = pictures
        if phone:
            assert y2 >= y1 + h1 - 1
        else:
            assert abs(y1 - y2) <= 1, pictures
            assert x2 >= x1 + w1 - 1
            assert max(w1, w2) <= card_w / 2, (card_w, pictures)
        for index, side in enumerate(("before", "after")):
            link = links.nth(index)
            expect(link).not_to_have_attribute("target", "_blank")
            href = link.evaluate("link => link.href")
            assert href.endswith(f"/media/form-{side}.png")
            opened = page.request.get(href)
            assert opened.ok and opened.body() == wide_picture()
            link.click()
            expect(page.locator(LARGE)).to_be_visible()
            assert len(context.pages) == 1
            page.keyboard.press("Escape")
            expect(page.locator(LARGE)).to_have_count(0)


# The four states of the box that says green or not green, each a verdict as `verdict.py`
# words it.
VERDICTS = (
    Verdict(look="quiet", icon="clock", word="not proposed yet:", text=NOT_YET),
    Verdict(look="done", icon="check", word="green:", text=GREEN),
    Verdict(
        look="you",
        icon=ALERT,
        word=not_green(2),
        reasons=msgspec.structs.replace(
            reasons("v", None), rows=reasons("v", None).rows[:2]
        ),
    ),
    Verdict(look="you", icon=ALERT, word=not_green(0)),
)
WIDTHS = ((1280, 900), (375, 812))
# A file name that no space breaks, as a file of the task's own may have.
LONG = "breaker-1-the-build-stopped-on-the-refund-line-of-the-receipt-and-its-total.md"
FIVE = "5 important decisions wait for a look"
INBOX = Link(
    href="https://inbox.example/threads/refund-line-on-receipt",
    label="Inbox",
    title="Open the task’s thread in the Inbox",
    out=True,
)
# The link to the tab Artifacts of a task whose events became one summary.
ARTIFACTS = Link(
    href=task(SLUG, "artifacts"),
    label="Artifacts",
    title="Open the tab Artifacts · key 5",
    icon="folder",
    frame=True,
)


def stopped(*, waits: bool, artifact: Link) -> Breaker:
    """The card "The build stopped" with its document, its handoff and a way through the
    Inbox, waiting for the owner or not."""
    return Breaker(
        waits=waits,
        head="The build stopped · breaker 1",
        why="The plan's task 2 failed twice",
        at=since(30, "30m"),
        document=document("breaker-1", "The build stopped: see [the plan](plan.md)."),
        artifact=artifact,
        handoff=Link(
            href=task(SLUG, "artifacts/handoff.md"),
            label="the handoff",
            title="Open the handoff on Artifacts",
            icon="file-lines",
            frame=True,
        ),
        ways=(
            Way(
                said="Answer in the Inbox, or type your answer in the task’s session on the Mac.",
                link=INBOX,
                kind="inbox",
            ),
        ),
    )


def cards(*, waits: bool = True, label: str = "breaker-1.md") -> Overview:
    """The Overview with every card that holds a plain link: earlier events, the merge
    review, the build stopped (parked when it does not wait), and what we are building with 5
    important decisions."""
    overview = panel.OVERVIEW
    assert overview.review is not None and overview.building is not None
    assert overview.building.important is not None
    artifact = Link(
        href=task(SLUG, f"artifacts/{label}"),
        label=label,
        title=f"Open {label} on Artifacts",
        icon="file-lines",
        frame=True,
    )
    return msgspec.structs.replace(
        overview,
        pruned=Pruned(
            events="412 events became one summary",
            kept="It keeps the task’s record and its documents",
            went="The rest went with them",
            files="Its folder holds 11 files",
            artifacts=ARTIFACTS,
        ),
        review=msgspec.structs.replace(overview.review, artifact=artifact),
        parked=None
        if waits
        else Put(since="Parked 2h ago", why="He waits for the shop’s answer"),
        breaker=stopped(waits=waits, artifact=artifact),
        building=msgspec.structs.replace(
            overview.building,
            important=msgspec.structs.replace(
                overview.building.important,
                label=label if label != "breaker-1.md" else FIVE,
            ),
        ),
    )


def drawn(board: Board, page: PlaywrightPage, overview: Overview) -> None:
    """Draw the panel with `overview` on the board's own address, with its own styles."""
    shown(board, page, msgspec.structs.replace(panel.OPEN, overview=overview))


def shown(board: Board, page: PlaywrightPage, opened: Panel) -> None:
    """Draw the panel `opened` on the board's own address, with its own styles."""
    url = f"{board.url}/"
    source = section(
        "page.html",
        Drawn(frame=frame.FRAME, tasks=columns.TASKS, panel=opened),
    )
    page.route(
        url,
        lambda route, *, body=source: route.fulfill(
            content_type="text/html", body=body
        ),
    )
    page.route("**/stream?**", lambda route: route.abort())
    visit(page, url, "#panel")


def verdict_at(page: PlaywrightPage) -> dict[str, float]:
    """The middle of the verdict's icon and of the first line box of its words, the bottom of
    its words, and where its list of reasons stands, if it has one."""
    return page.locator("#verdict").evaluate(
        """card => {
          const mark = card.querySelector(':scope > svg.ic').getBoundingClientRect();
          const words = [...card.querySelector(':scope > b').getClientRects()];
          const listed = card.querySelector(':scope > .reasons');
          const inside = card.getBoundingClientRect();
          const said = {
            icon: mark.top + mark.height / 2,
            line: words[0].top + words[0].height / 2,
            first_top: words[0].top,
            first_bottom: words[0].bottom,
            last_bottom: words.at(-1).bottom,
            content_left: inside.left + parseFloat(getComputedStyle(card).paddingLeft),
            overflow: card.scrollWidth - card.clientWidth,
          };
          if (listed) {
            const at = listed.getBoundingClientRect();
            said.list_top = at.top;
            said.list_left = at.left;
          }
          return said;
        }"""
    )


def test_the_verdict_icon_sits_level_with_the_first_line_of_its_words(
    board: Board,
    window: OpenWindow,
    subtests: pytest.Subtests,
) -> None:
    for screen in WIDTHS:
        page = window(screen, phone=screen[0] < 700).pages[0]
        for shown in VERDICTS:
            with subtests.test(screen=screen, word=shown.word):
                drawn(
                    board, page, msgspec.structs.replace(panel.OVERVIEW, verdict=shown)
                )
                found = verdict_at(page)
                assert abs(found["icon"] - found["line"]) <= 1, found
                assert found["first_top"] <= found["icon"] <= found["first_bottom"], (
                    found
                )
                assert found["overflow"] <= 1, found
                if shown.reasons is None:
                    assert "list_top" not in found, found
                    continue
                expect(page.locator("#verdict .reasons > li")).to_have_count(2)
                assert found["list_top"] >= found["last_bottom"], found
                assert abs(found["list_left"] - found["content_left"]) <= 1, found


# The look of a link of the board's own (`board.css`, `.app .inbox-link, .app .rtext a, ...`),
# read from a link of that rule beside the link it is compared with, and the warning color.
LOOK = """link => {
  const probe = document.createElement('a');
  probe.className = 'inbox-link';
  probe.href = '#look';
  probe.textContent = 'look';
  link.parentElement.append(probe);
  const warn = document.createElement('span');
  warn.style.color = 'color-mix(in srgb, var(--you) 58%, var(--fg))';
  link.parentElement.append(warn);
  const keys = ['color', 'text-decoration-line', 'text-decoration-color', 'text-underline-offset'];
  const got = getComputedStyle(link), want = getComputedStyle(probe);
  const said = {
    got: keys.map(key => got.getPropertyValue(key)),
    want: keys.map(key => want.getPropertyValue(key)),
    warn: getComputedStyle(warn).color,
  };
  probe.remove();
  warn.remove();
  const icon = link.querySelector('svg.ic');
  if (icon) {
    const range = document.createRange();
    range.selectNodeContents(link);
    range.setStartAfter(icon);
    const words = range.getClientRects()[0];
    const mark = icon.getBoundingClientRect();
    said.icon_color = getComputedStyle(icon).color;
    said.gap = words.left - mark.right;
    said.icon = mark.top + mark.height / 2;
    said.first_top = words.top;
    said.first_bottom = words.bottom;
  }
  return said;
}"""


class Look(msgspec.Struct, frozen=True, kw_only=True):
    """What `LOOK` reads of a link: its color, underline, underline's color and offset, those of
    a link of the board's own, the warning color, and, when it has an icon, the icon's color,
    the gap after it, its middle, and the top and bottom of the first line of its words."""

    got: list[str]
    want: list[str]
    warn: str
    icon_color: str | None = None
    gap: float | None = None
    icon: float = 0
    first_top: float = 0
    first_bottom: float = 0


def look_of(link: Locator) -> Look:
    """What `LOOK` reads of `link`."""
    return msgspec.convert(link.evaluate(LOOK), Look)


def icon_on_first_line(found: Look) -> None:
    """Check that the icon of a link, when it has one, stands on the first line of its words."""
    if found.gap is None:
        return
    assert found.first_top <= found.icon <= found.first_bottom, found


def looks_like_the_board(link: Locator) -> Look:
    """Check that `link` has the board's link look, and, when it has an icon, a gap after it
    and the icon on the first line of its words; its reading."""
    found = look_of(link)
    assert found.got == found.want, found
    if found.gap is not None:
        assert 3 <= found.gap <= 8, found
    icon_on_first_line(found)
    return found


def test_the_decisions_line_takes_the_board_link_look_in_light_and_dark(
    board: Board,
    window: OpenWindow,
) -> None:
    for dark in (False, True):
        page = window(DESKTOP, dark=dark).pages[0]
        drawn(board, page, cards())
        line = page.locator("#building > a", has_text=FIVE)
        expect(line).to_have_text(FIVE)
        found = looks_like_the_board(line)
        assert found.icon_color == found.warn, found
        assert found.warn != found.want[0], found


# Chromium's own colors of a link: blue before a visit, purple after one.
BROWSER_LINKS = ((0, 0, 238), (85, 26, 139))


def browser_colored(picture: bytes) -> int:
    """The pixels of `picture` near a color the browser gives a link of no style."""
    with Image.open(BytesIO(picture)) as image:
        data = image.convert("RGB").tobytes()
        return sum(
            1
            for pixel in zip(data[0::3], data[1::3], data[2::3], strict=True)
            if any(
                sum(abs(got - want) for got, want in zip(pixel, color, strict=True))
                < 60
                for color in BROWSER_LINKS
            )
        )


def test_the_decisions_line_opens_its_tab_and_keeps_its_color_once_clicked(
    board: Board,
    window: OpenWindow,
) -> None:
    page = window(DESKTOP).pages[0]
    visit(page, board.task(RECEIPT), "#building")
    page.locator("#building > a", has_text="important decision").click()
    expect(page.locator("#ptab-criteria")).to_have_attribute("aria-current", "page")
    expect(page.locator("#decisions")).to_be_visible()
    visit(page, board.task(RECEIPT), "#building")
    line = page.locator("#building > a", has_text="important decision")
    assert browser_colored(line.screenshot()) == 0
    looks_like_the_board(line)


def test_every_plain_link_of_a_panel_card_takes_the_board_link_look(
    board: Board,
    window: OpenWindow,
    subtests: pytest.Subtests,
) -> None:
    plain = (
        "#pruned > a",
        "#merge-review > a",
        "#breaker > a >> nth=0",
        "#breaker > a >> nth=1",
        "#breaker .answer-way a",
    )
    for dark in (False, True):
        page = window(DESKTOP, dark=dark).pages[0]
        for waits in (True, False):
            drawn(board, page, cards(waits=waits))
            expect(page.locator("#parked-card")).to_have_count(0 if waits else 1)
            for where in plain:
                with subtests.test(dark=dark, waits=waits, link=where):
                    link = page.locator(where)
                    expect(link).to_have_count(1)
                    looks_like_the_board(link)
            with subtests.test(dark=dark, waits=waits, link="their own"):
                inside = page.locator("#breaker .md a").first
                expect(inside).to_have_text("the plan")
                found = look_of(inside)
                assert found.got[1] == "underline", found
                assert found.got[2] == found.got[0], found
                ref = page.locator("#verdict .rs-to").first
                assert (
                    ref.evaluate("link => getComputedStyle(link).textDecorationLine")
                    == "none"
                )


def went(tab: str) -> Went:
    """The card of a tab of a summarized task, whose detail went with its events."""
    return Went(
        id=f"went-{tab}",
        said=f"The {tab} went with its events: they became one summary.",
        artifacts=ARTIFACTS,
    )


# The three tabs of a summarized task that show the card of what went, each with that card.
WENT_TABS = (
    Panel(
        slug=SLUG,
        shows="criteria",
        head=panel.HEAD,
        tabs=panel.tabs("criteria"),
        criteria=Criteria(went=went("criteria")),
    ),
    Panel(
        slug=SLUG,
        shows="checks",
        head=panel.HEAD,
        tabs=panel.tabs("checks"),
        checks=Checks(went=went("checks")),
    ),
    Panel(
        slug=SLUG,
        shows="timeline",
        head=panel.HEAD,
        tabs=panel.tabs("timeline"),
        timeline=Timeline(went=went("timeline")),
    ),
)


def test_the_artifacts_link_of_a_summarized_tab_takes_the_board_link_look(
    board: Board,
    window: OpenWindow,
    subtests: pytest.Subtests,
) -> None:
    for dark in (False, True):
        page = window(DESKTOP, dark=dark).pages[0]
        for opened in WENT_TABS:
            shown(board, page, opened)
            with subtests.test(dark=dark, tab=opened.shows):
                link = page.locator(f"#went-{opened.shows} > a")
                expect(link).to_have_text("Artifacts")
                looks_like_the_board(link)


def file_of(name: str, label: str) -> Link:
    """A file of a breaker on the tab Artifacts, as the breaker's row links it."""
    return Link(
        href=task(SLUG, f"artifacts/{name}"),
        label=label,
        title=f"Open {name} on Artifacts",
        frame=True,
    )


FILES = Part(
    label="Its files",
    links=(
        file_of("breaker-1.md", "the document"),
        file_of("handoff.md", "the handoff"),
    ),
)
# The card Decisions with two breakers: one that waits for the owner, and one his decision 3
# helped, with the link to that decision.
BREAKERS = Panel(
    slug=SLUG,
    shows="criteria",
    head=panel.HEAD,
    tabs=panel.tabs("criteria"),
    criteria=Criteria(
        decisions_said="2 breakers",
        decisions=(
            Decision(
                kind="breaker",
                id=1,
                look="you",
                important="The plan's task 2 failed twice",
                mark="breaker",
                what="The refund line of the receipt",
                chose="The plan's task 2 failed twice",
                who="it waits for you · 08:10",
                parts=(Part(label="Now", text="It waits for you"), FILES),
            ),
            Decision(
                kind="breaker",
                id=2,
                look="done",
                mark="breaker",
                what="The total under the refund line",
                chose="The plan's task 2 failed twice",
                who="helped by your decision 3 · 07:40",
                parts=(
                    Part(
                        label="Now",
                        text="Helped by your decision 3",
                        links=(
                            Link(
                                href="#dec-3",
                                label="decision 3",
                                title="Decision 3, your help",
                                anchor="dec-3",
                            ),
                        ),
                    ),
                    FILES,
                ),
            ),
        ),
    ),
)


def test_the_links_of_a_breaker_row_take_the_board_link_look(
    board: Board,
    window: OpenWindow,
    subtests: pytest.Subtests,
) -> None:
    for dark in (False, True):
        page = window(DESKTOP, dark=dark).pages[0]
        shown(board, page, BREAKERS)
        helped = page.locator("#breaker-2")
        helped.locator("summary").click()
        expect(helped).to_have_attribute("open", "")
        for row, count in (("#breaker-1", 2), ("#breaker-2", 3)):
            links = page.locator(f"#decisions {row} .dec-body a")
            expect(links).to_have_count(count)
            for index in range(count):
                with subtests.test(dark=dark, row=row, link=index):
                    link = links.nth(index)
                    expect(link).to_be_visible()
                    looks_like_the_board(link)


def test_the_changed_links_and_the_verdict_stay_whole_on_a_phone_and_a_desktop(
    board: Board,
    window: OpenWindow,
    subtests: pytest.Subtests,
) -> None:
    links = (
        "#building > a",
        "#pruned > a",
        "#merge-review > a",
        "#breaker > a >> nth=0",
        "#breaker > a >> nth=1",
        "#breaker .answer-way a",
    )
    for screen in WIDTHS:
        page = window(screen, phone=screen[0] < 700).pages[0]
        for label in ("breaker-1.md", LONG):
            drawn(board, page, cards(label=label))
            for where in links:
                with subtests.test(screen=screen, label=label, link=where):
                    link = page.locator(where)
                    card = link.locator(
                        "xpath=ancestor::section[contains(@class, 'card')][1]"
                    )
                    icon_on_first_line(look_of(link))
                    within(link, card)
            with subtests.test(screen=screen, label=label, link="verdict"):
                within(page.locator("#verdict > b"), page.locator("#verdict"))


# The left and right ends of every line box of a part's words.
ENDS = """part => {
  const range = document.createRange();
  range.selectNodeContents(part);
  const lines = [...range.getClientRects()];
  return [Math.min(...lines.map(line => line.left)), Math.max(...lines.map(line => line.right))];
}"""


def within(part: Locator, card: Locator) -> None:
    """Check that `part` and each line of its words stand inside `card`, and that `card`
    does not scroll sideways."""
    x, _, w, _ = box(part)
    left, right = part.evaluate(ENDS)
    card_x, _, card_w, _ = box(card)
    edge = card_x + card_w + 1
    assert card_x - 1 <= min(x, left), (box(part), left, box(card))
    assert max(x + w, right) <= edge, (box(part), right, box(card))
    assert card.evaluate("card => card.scrollWidth <= card.clientWidth + 1")
