"""The switch of the scheme on the docs: light, dark and system in the header of each page, system
at a first visit, a page that follows the device while system is on, a scheme that Zensical saved
before the switch that no longer counts, the marks and the pictures of the page's scheme, and a
chart that turns with a click.

The site is built as `.github/workflows/pages.yml` builds it, once, and served over loopback, as
GitHub Pages serves it: the docs under /docs/, so Zensical's keys of localStorage have the scope
/docs/, as they have /lem/docs/ on the published site.
"""

import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from browser.board_ui import box, in_screen
from unit.guides import built

if TYPE_CHECKING:
    from collections.abc import Iterator

    from playwright.sync_api import Page

    from browser.conftest import OpenWindow

NAMES = ["light", "dark", "system"]
PHONE = (375, 812)
COMPUTER = (1280, 900)
# What Zensical's palette saved at a first visit in the day, before the switch: the light entry,
# under its key of the docs' scope (the bundle's __md_set, partials/javascripts/base.html).
ZENSICAL_KEY = "/docs/.__palette"
ZENSICAL_LIGHT = {
    "index": 0,
    "color": {
        "media": "(prefers-color-scheme: light)",
        "scheme": "default",
        "primary": "custom",
        "accent": "custom",
    },
}
# A page that loads its many files at once outran the five connections that wait by default, and
# the server dropped some of them (the night mark, the bundle, on 2026-11-27).
WAITING = 128
SCHEME = "() => [document.documentElement.dataset.lemScheme, document.body.dataset.mdColorScheme]"
PRESSED = """() => [...document.querySelectorAll('.md-header [data-lem-scheme-pick]')]
  .map(button => [button.title, button.getAttribute('aria-pressed')])"""
# The color of a chart's lines as the page draws it now.
CHART_LINE = "() => getComputedStyle(document.querySelector('figure.lem-chart-drawn .pele-edges')).stroke"


@pytest.fixture(scope="module")
def docs(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    """The address of the built docs on a loopback server."""
    result = built.build(tmp_path_factory.mktemp("site-scheme"))
    assert result.code == 0, result.said

    class Server(ThreadingHTTPServer):
        request_queue_size = WAITING

    server = Server(
        ("127.0.0.1", 0),
        partial(SimpleHTTPRequestHandler, directory=str(result.root)),
    )
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/docs/"
    finally:
        server.shutdown()
        server.server_close()


def opened(page: Page, address: str) -> None:
    got = page.goto(address, wait_until="load")
    assert got is not None
    assert got.ok, address


def mark_no_reload(page: Page) -> None:
    """Leave a mark in the page's window that a reload would take away."""
    page.evaluate("() => { window.lemNoReload = true }")


def not_reloaded(page: Page) -> bool:
    return page.evaluate("() => window.lemNoReload === true")


def test_a_first_visit_has_system_pressed_and_each_button_gives_its_name(
    docs: str, window: OpenWindow
) -> None:
    page = window(COMPUTER).pages[0]
    opened(page, docs + "install/")
    header = page.locator("header.md-header")
    buttons = header.locator("[data-lem-scheme-switch] button")
    expect(buttons).to_have_count(3)
    assert page.evaluate(PRESSED) == [
        ["light", "false"],
        ["dark", "false"],
        ["system", "true"],
    ]
    for index, name in enumerate(NAMES):
        button = header.get_by_role("button", name=name, exact=True)
        expect(button).to_have_accessible_name(name)
        assert button.get_attribute("title") == name
        expect(buttons.nth(index)).to_have_accessible_name(name)
    expect(header.get_by_role("group", name="Color scheme")).to_be_visible()


def test_the_three_buttons_stand_in_the_header_of_a_phone_beside_the_search(
    docs: str, window: OpenWindow
) -> None:
    page = window(PHONE, phone=True).pages[0]
    opened(page, docs + "install/")
    header = page.locator("header.md-header")
    search = header.locator('label[for="__search"]')
    _, header_top, _, header_height = box(header)
    search_left, *_ = box(search)
    for name in NAMES:
        button = header.get_by_role("button", name=name, exact=True)
        expect(button).to_be_visible()
        in_screen(button, PHONE)
        left, top, width, height = box(button)
        assert header_top <= top and top + height <= header_top + header_height, name
        assert left + width <= search_left, f"{name} stands over the search button"


@pytest.mark.parametrize("dark", [False, True], ids=["light", "dark"])
def test_with_system_on_the_page_follows_the_device_with_no_reload(
    docs: str, window: OpenWindow, *, dark: bool
) -> None:
    page = window(COMPUTER, dark=dark).pages[0]
    opened(page, docs + "install/")
    now, other = ("dark", "light") if dark else ("light", "dark")
    zensical = {"light": "default", "dark": "slate"}
    assert page.evaluate(SCHEME) == [now, zensical[now]]
    mark_no_reload(page)
    page.emulate_media(color_scheme=other)
    page.wait_for_function(
        f"() => document.documentElement.dataset.lemScheme === '{other}'"
    )
    assert page.evaluate(SCHEME) == [other, zensical[other]]
    assert not_reloaded(page)


def test_a_scheme_zensical_saved_before_the_switch_gives_way_to_the_device(
    docs: str, window: OpenWindow
) -> None:
    # The owner's Safari saved "light" at his first visit in the day; in the evening macOS is dark.
    page = window(COMPUTER, dark=True).pages[0]
    opened(page, docs + "install/")
    page.evaluate(
        "([key, value]) => localStorage.setItem(key, value)",
        [ZENSICAL_KEY, json.dumps(ZENSICAL_LIGHT)],
    )
    opened(page, docs + "install/")
    assert page.evaluate(f"() => localStorage.getItem('{ZENSICAL_KEY}')") is not None
    assert page.evaluate(SCHEME) == ["dark", "slate"]
    assert page.evaluate(PRESSED)[2] == ["system", "true"]


def test_dark_picked_while_the_device_is_light_shows_the_night_mark_favicon_and_pictures(
    docs: str, window: OpenWindow
) -> None:
    page = window(COMPUTER).pages[0]
    opened(page, docs + "phone/")
    header = page.locator("header.md-header")
    picture = page.locator("article picture img").first
    favicon = (
        "() => [...document.querySelectorAll('link[rel~=icon]')].map(link => link.href)"
    )
    expect(header.locator(".lem-mark-day")).to_be_visible()
    expect(header.locator(".lem-mark-night")).to_be_hidden()
    page.wait_for_function(
        "img => img.complete && img.currentSrc", arg=picture.element_handle()
    )
    assert picture.evaluate("img => img.currentSrc").endswith("/phone-light.png")
    assert page.evaluate(favicon) == [docs + "assets/lem-mark.svg"]

    header.get_by_role("button", name="dark", exact=True).click()
    assert page.evaluate(SCHEME) == ["dark", "slate"]
    assert page.evaluate(PRESSED)[1] == ["dark", "true"]
    expect(header.locator(".lem-mark-night")).to_be_visible()
    expect(header.locator(".lem-mark-day")).to_be_hidden()
    page.wait_for_function(
        "img => img.currentSrc.endsWith('/phone-dark.png')",
        arg=picture.element_handle(),
    )
    assert page.evaluate(favicon) == [docs + "assets/lem-mark-night.svg"]

    # The pick holds on the next page, while the device is still light.
    opened(page, docs + "install/")
    assert page.evaluate(SCHEME) == ["dark", "slate"]
    assert page.evaluate(PRESSED)[1] == ["dark", "true"]


def test_a_click_of_dark_turns_a_chart_with_no_reload(
    docs: str, window: OpenWindow
) -> None:
    page = window(COMPUTER).pages[0]
    opened(page, docs + "merge/")
    page.wait_for_selector("figure.lem-chart-drawn .pele-edges")
    light = page.evaluate(CHART_LINE)
    mark_no_reload(page)
    page.locator("header.md-header").get_by_role(
        "button", name="dark", exact=True
    ).click()
    dark = page.evaluate(CHART_LINE)
    # lem-site.css: --pele-line is --lem-dim, #62615e in light and #9d9d9b in dark.
    assert (light, dark) == ("rgb(98, 97, 94)", "rgb(157, 157, 155)")
    assert not_reloaded(page)
    page.locator("header.md-header").get_by_role(
        "button", name="light", exact=True
    ).click()
    assert page.evaluate(CHART_LINE) == light
