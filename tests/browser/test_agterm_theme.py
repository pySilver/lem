"""Every page of Lem that agterm opens takes the colors of agterm's theme, and outside agterm Lem's
own palette, light or dark by the system (task board-follows-agterm-theme, criteria 1, 2, 3, 5, 6
and 7, decisions 6 to 8).

A stand-in does for a page what agterm does (`HtmlOverlayTheme.script(themed:)` in agterm's
`agtermCore/Sources/agtermCore/HtmlOverlay.swift`): a script that runs before the page's own
prepends to `<html>` one `style#agterm-theme` with agterm's own text, `:where(html) { ... }`, with
`color-scheme` and `color` before the variables for a file page, and sets no property on the
element. A theme change is what agterm's `applyTheme` does: the next load gets the new text, and
the open document stays as it was. So the stand-in reads which theme to write from the tab's
`sessionStorage`, which a reload keeps.

The themes' values are those of agterm's theme files (`Contents/Resources/ghostty/themes/Nord`,
`Catppuccin Latte` and `Hot Dog Stand` of agterm 0.44.1, read on 2026-12-05). A browser computes a
`color-mix()` at a precision of its own, so a mix is compared with the one the test computes from
the theme's two colors, with a tolerance of 1 in 255 for each channel.

Run `BOARD_THEME_SHOTS=DIR .venv/bin/python -I -B tests --level browser
tests/browser/test_agterm_theme.py` to keep a picture of the board under Nord and one under
Catppuccin Latte in DIR: Chromium's pictures with agterm's own stylesheet text, not agterm's.
"""

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

import msgspec
from playwright.sync_api import expect

from browser import test_joined_switcher, test_workspace_index
from browser.board_ui import RECEIPT, WAIT, visit
from browser.test_keys import seed
from fixtures.board.moments import NOW
from lem.app.owner import forge

if TYPE_CHECKING:
    from playwright.sync_api import BrowserContext, Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board

ROOT = Path(__file__).resolve().parents[2]
HANDOVER = ROOT / "skills/lem/assets/handover.html"
# The key of the tab's `sessionStorage` that names the theme the stand-in writes at a load.
CHOSEN = "agterm-stand-in-theme"
# The mixes of the agterm rule of lem.css (decision 3): the share of the text in the background.
CARD, LINE, DIM = 0.045, 0.11, 0.64
# A channel of a color the browser computed may differ from the test's by this much, of 255.
TOLERANCE = 1

type RGB = tuple[float, float, float]

# The fixtures that draw the page of every workspace and the joined machines' switcher, from the
# cases of those pages: a fixture is a name of this module too.
two_machines = test_workspace_index.two_machines
desk = test_joined_switcher.desk
joined_board = test_joined_switcher.joined_board


@dataclass(frozen=True)
class Theme:
    """A theme as agterm reads it: its background, its text, dark or not by agterm's own rule
    (`ThemeBrightness.isDark`, Rec. 601 luminance under 0.5), and its 16 colors by slot."""

    name: str
    background: str
    foreground: str
    dark: bool
    slots: tuple[str, ...]


def palette(colors: str) -> tuple[str, ...]:
    """A theme's 16 colors, slot 0 first, from a text that gives them in order."""
    found = tuple(colors.split())
    assert len(found) == 16, colors
    return found


NORD = Theme(
    name="Nord",
    background="#2e3440",
    foreground="#d8dee9",
    dark=True,
    slots=palette(
        "#3b4252 #bf616a #a3be8c #ebcb8b #81a1c1 #b48ead #88c0d0 #e5e9f0"
        " #596377 #bf616a #a3be8c #ebcb8b #81a1c1 #b48ead #8fbcbb #eceff4"
    ),
)
LATTE = Theme(
    name="Catppuccin Latte",
    background="#eff1f5",
    foreground="#4c4f69",
    dark=False,
    slots=palette(
        "#bcc0cc #d20f39 #40a02b #df8e1d #1e66f5 #ea76cb #179299 #5c5f77"
        " #acb0be #e7103f #46b02f #e49931 #3878f6 #ef95d7 #19a1a8 #6c6f85"
    ),
)
# Dark by agterm's rule (Rec. 601 luminance 0.407), light by Lem's (WCAG luminance 0.200, above
# 0.18): a file page gets agterm's `color-scheme: dark`, and Lem still marks it light.
HOT_DOG_STAND = Theme(
    name="Hot Dog Stand",
    background="#ea3323",
    foreground="#ffffff",
    dark=True,
    slots=palette(
        "#000000 #ffff54 #ffff54 #ffff54 #000000 #ffff54 #ffffff #c6c6c6"
        " #000000 #ffff54 #ffff54 #ffff54 #000000 #ffff54 #ffffff #c6c6c6"
    ),
)
THEMES = (NORD, LATTE, HOT_DOG_STAND)
# Lem's own palette (lem.css, `:root` and `:root[data-palette="dark"]`).
LEM_DARK, LEM_LIGHT, LEM_LEAD = "#1a1813", "#fbf9f5", "#33a6a0"
# Prepends agterm's style element, as agterm's own script does, with the theme the tab names. At
# document start WebKit has the root element already, and Chromium does not yet: the stand-in
# waits for the root, and keeps on the window whether lem.js had marked the root by then
# (`agtermStandInLate`), so that a case can show that the style was there before lem.js ran.
STAND_IN = """(([sheets, first]) => {
  const style = document.createElement('style')
  style.id = 'agterm-theme'
  style.textContent = sheets[sessionStorage.getItem(KEY) || first]
  const put = () => {
    document.documentElement.prepend(style)
    window.agtermStandInLate = 'palette' in document.documentElement.dataset
  }
  if (document.documentElement) return put()
  new MutationObserver((_, watch) => {
    if (!document.documentElement) return
    watch.disconnect()
    put()
  }).observe(document, { childList: true })
})(ARGS)"""
COLOR = re.compile(
    r"color\(srgb (?P<srgb>[-\d.e]+ [-\d.e]+ [-\d.e]+)|rgba?\((?P<rgb>[\d.]+, [\d.]+, [\d.]+)"
)


def stylesheet(theme: Theme, *, themed: bool) -> str:
    """agterm's text for the theme (`HtmlOverlayTheme.stylesheet(themed:)`): the scheme and the
    text color first on a file page, then the variables."""
    scheme = "dark" if theme.dark else "light"
    look = f"color-scheme: {scheme}; color: {theme.foreground}; " if themed else ""
    slots = "".join(
        f"--agterm-color-{slot}: {color}; " for slot, color in enumerate(theme.slots)
    )
    return (
        f":where(html) {{ {look}--agterm-background: {theme.background}; "
        f"--agterm-foreground: {theme.foreground}; {slots}}}"
    )


def stand_in(context: BrowserContext, first: Theme, *, themed: bool = False) -> None:
    """Make every load of the context's pages a page that agterm opens under `first`, or under
    the theme the tab's `sessionStorage` names; `themed` for a file page."""
    sheets = {theme.name: stylesheet(theme, themed=themed) for theme in THEMES}
    script = STAND_IN.replace("KEY", json.dumps(CHOSEN)).replace(
        "ARGS", json.dumps([sheets, first.name])
    )
    context.add_init_script(script=script)


def rgb(code: str) -> RGB:
    return (int(code[1:3], 16), int(code[3:5], 16), int(code[5:7], 16))


def mixed(theme: Theme, share: float) -> RGB:
    """The theme's text at `share` in its background, as `color-mix(in srgb, ...)` makes it."""
    top, under = rgb(theme.foreground), rgb(theme.background)
    return (
        top[0] * share + under[0] * (1 - share),
        top[1] * share + under[1] * (1 - share),
        top[2] * share + under[2] * (1 - share),
    )


def parsed(css: str) -> RGB:
    """The first color of a computed value, on a scale of 255."""
    found = COLOR.search(css)
    assert found is not None, css
    if found["srgb"]:
        red, green, blue = (float(part) * 255 for part in found["srgb"].split())
    else:
        red, green, blue = (float(part) for part in found["rgb"].split(", "))
    return (red, green, blue)


def style_of(part: Locator, key: str) -> str:
    return part.evaluate("(node, key) => getComputedStyle(node)[key]", key)


def shows(part: Locator, key: str, color: str | RGB) -> None:
    """The computed `key` of `part` (its first color, for a shadow) is `color`, within the
    tolerance."""
    want = rgb(color) if isinstance(color, str) else color
    found = style_of(part, key)
    got = parsed(found)
    assert (
        max(abs(have - need) for have, need in zip(got, want, strict=True)) <= TOLERANCE
    ), f"{key} is {found}, not {color}"


def board_page(window: OpenWindow, theme: Theme | None, *, dark: bool = True) -> Page:
    """A page of a desktop window, in agterm under `theme`, or with no agterm at all."""
    context = window(dark=dark, scale=2)
    if theme is not None:
        stand_in(context, theme)
    page = context.pages[0]
    page.set_default_timeout(WAIT)
    page.clock.set_fixed_time(NOW)
    return page


def shot(page: Page, name: str) -> None:
    folder = os.environ.get("BOARD_THEME_SHOTS")
    if folder:
        Path(folder).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=Path(folder) / name, animations="disabled")


def surfaces(page: Page, theme: Theme) -> None:
    """The page's background and text are the theme's, and a card of the lead its mark of slot
    6, its line and its dim time the mixes of the theme's text in its background."""
    root = page.locator("html")
    expect(root).to_have_attribute("data-theme", "agterm")
    expect(page.locator("style#agterm-theme")).to_have_count(1)
    body = page.locator("body")
    shows(body, "backgroundColor", theme.background)
    shows(body, "color", theme.foreground)
    lead = page.locator("#kanban .tc.a-lead").first
    shows(lead, "boxShadow", theme.slots[6])
    shows(lead, "borderTopColor", mixed(theme, LINE))
    shows(lead.locator(".tc-time"), "color", mixed(theme, DIM))


def lems_own(page: Page, background: str) -> None:
    """The page has Lem's own palette: no mark of agterm, Lem's background, Lem's lead."""
    expect(page.locator("html")).not_to_have_attribute("data-theme", "agterm")
    shows(page.locator("body"), "backgroundColor", background)
    shows(page.locator("#kanban .tc.a-lead").first, "boxShadow", LEM_LEAD)


def conflicting(board: Board) -> None:
    """The forge's last look calls the refund line's pull request conflicting at the head Lem
    proposed, as the board server writes it (`forge.json`, `board/duties/forge_look.py`)."""
    landing = board.record(RECEIPT).landing
    assert landing is not None and landing.proposed is not None
    seen = forge.Seen(head=landing.proposed.tip, mergeable=forge.CONFLICTING)
    look = forge.Look(seen={RECEIPT: seen})
    (board.state / forge.LOOK).write_bytes(msgspec.json.encode(look))


def test_under_nord_the_board_takes_the_themes_colors_and_its_marks_by_slot(
    board: Board, window: OpenWindow
) -> None:
    """Criteria 1 and 2: the background, the text, a card's fill, line and dim text, and the
    marks of the lead (slot 6), a merged card (slot 2) and a conflict row (slot 1)."""
    page = board_page(window, NORD)
    visit(page, f"{board.url}/", "#kanban")
    surfaces(page, NORD)
    expect(page.locator("html")).to_have_attribute("data-palette", "dark")
    # In the dark palette a card lies on `--tile`, which is `--card` (board.css).
    shows(
        page.locator("#kanban .tc.a-lead").first, "backgroundColor", mixed(NORD, CARD)
    )
    shows(page.locator("#kanban .tc.a-done").first, "boxShadow", NORD.slots[2])
    shot(page, "board-nord.png")
    conflicting(board)
    visit(page, f"{board.url}/waits", "#waits-list")
    row = page.locator(f"#waits-list .wrow.a-bad[data-task='{RECEIPT}']")
    expect(row).to_contain_text("conflicts")
    shows(row, "boxShadow", NORD.slots[1])


def test_a_light_theme_gives_the_light_page_its_colors_and_the_day_logo(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 3: under Catppuccin Latte, with the system in dark mode, the page is light."""
    page = board_page(window, LATTE)
    visit(page, f"{board.url}/", "#kanban")
    surfaces(page, LATTE)
    expect(page.locator("html")).to_have_attribute("data-palette", "light")
    logo = page.locator("#side .brand .mark")
    expect(logo.locator("img.day")).to_be_visible()
    expect(logo.locator("img.night")).to_be_hidden()
    shot(page, "board-catppuccin-latte.png")


def test_outside_agterm_the_board_keeps_lems_palette_and_follows_the_system(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 5, decision 7: the same board with no variables shows Lem's dark palette, then
    Lem's light one when the system turns light with no reload; with Nord's variables, Nord's
    colors and none of Lem's."""
    page = board_page(window, None)
    visit(page, f"{board.url}/", "#kanban")
    lems_own(page, LEM_DARK)
    page.emulate_media(color_scheme="light")
    expect(page.locator("html")).to_have_attribute("data-palette", "light")
    lems_own(page, LEM_LIGHT)
    page.context.close()
    themed = board_page(window, NORD)
    visit(themed, f"{board.url}/", "#kanban")
    surfaces(themed, NORD)


def test_a_theme_change_shows_at_the_next_load_and_not_on_the_open_page(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 6: agterm writes Catppuccin Latte for the next load; the open board keeps Nord's
    colors, and after a reload it shows Latte's."""
    page = board_page(window, NORD)
    visit(page, f"{board.url}/", "#kanban")
    surfaces(page, NORD)
    page.evaluate(
        "([key, name]) => sessionStorage.setItem(key, name)", [CHOSEN, LATTE.name]
    )
    surfaces(page, NORD)
    page.reload(wait_until="load")
    expect(page.locator("#kanban")).to_be_visible()
    surfaces(page, LATTE)
    expect(page.locator("html")).to_have_attribute("data-palette", "light")


def test_a_refresh_of_the_board_from_its_stream_keeps_the_theme(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 1: a Turbo refresh is no load, and the page keeps agterm's style element and
    the theme's colors after it."""
    page = board_page(window, NORD)
    visit(page, f"{board.url}/", "#kanban")
    expect(page.locator("#status .st-live")).to_contain_text("live", timeout=WAIT)
    seed(board, "a-card-after-the-refresh", "A card the refresh brings")
    expect(page.locator("#card-a-card-after-the-refresh")).to_be_visible(timeout=WAIT)
    surfaces(page, NORD)


def test_the_workspace_list_takes_the_theme(
    two_machines: tuple[Board, int], window: OpenWindow
) -> None:
    """Criterion 7: the page of every workspace under Nord, a row's box the mix of `--card`."""
    board, _ = two_machines
    page = board_page(window, NORD)
    parts = urlsplit(board.url)
    root = f"{parts.scheme}://{parts.netloc}/"
    visit(page, root, ".workspace-list")
    expect(page.locator("html")).to_have_attribute("data-theme", "agterm")
    shows(page.locator("body"), "backgroundColor", NORD.background)
    shows(page.locator(".workspace").first, "backgroundColor", mixed(NORD, CARD))


def test_the_joined_machines_switcher_takes_the_theme(
    joined_board: Board, window: OpenWindow
) -> None:
    """Criterion 7: the opened switcher of the joined machines under Nord."""
    page = board_page(window, NORD)
    visit(page, f"{joined_board.url}/")
    page.locator("#ws-switcher summary").click()
    menu = page.locator("#ws-switcher .ws-menu")
    expect(menu).to_be_visible()
    shows(menu, "backgroundColor", NORD.background)


def test_the_handover_as_a_file_page_takes_the_theme_and_lems_rule_for_the_logo(
    window: OpenWindow,
) -> None:
    """Criterion 7, decision 2: the hand-over, a file page, under agterm's file form of Hot Dog
    Stand (`color-scheme: dark` before the variables) has the theme's background and Lem's
    light mark with the day logo."""
    context = window(dark=True)
    stand_in(context, HOT_DOG_STAND, themed=True)
    page = context.pages[0]
    page.goto(HANDOVER.as_uri())
    assert page.evaluate("window.agtermStandInLate") is False, "lem.js ran first"
    root = page.locator("html")
    expect(root).to_have_attribute("data-theme", "agterm")
    expect(root).to_have_attribute("data-palette", "light")
    shows(page.locator("body"), "backgroundColor", HOT_DOG_STAND.background)
    logo = page.locator(".mark").first
    expect(logo.locator("svg").first).to_be_visible()
    expect(logo.locator("svg").last).to_be_hidden()
