"""The landing page's first screen, in both palettes, and its install lines on a phone."""

import itertools
from typing import TYPE_CHECKING

import pytest

from browser.board_ui import box, in_screen
from unit.guides import built
from unit.guides.test_guides import WHERE

if TYPE_CHECKING:
    from browser.conftest import OpenWindow

# The first screen of the site on main (tests/test-site.sh).
SCREEN = (1280, 800)
# Three iPhone widths, as the layout's cases take them (test_site_layout.py).
PHONES = ((375, 812), (390, 844), (430, 932))
# Each install line as the reader sees it: the text of each of its lines on the screen, in order.
INSTALL_LINES = """() => [...document.querySelectorAll('.install .cmd code')].map(code => {
  const lines = []
  const range = document.createRange()
  const walker = document.createTreeWalker(code, NodeFilter.SHOW_TEXT)
  let top = null
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    for (let at = 0; at < node.length; at++) {
      range.setStart(node, at)
      range.setEnd(node, at + 1)
      const box = range.getClientRects()[0]
      if (!box) continue
      if (top === null || Math.round(box.top) > top) { lines.push(''); top = Math.round(box.top) }
      lines[lines.length - 1] += node.data[at]
    }
  }
  return lines
})"""


@pytest.fixture(scope="module")
def homepage(tmp_path_factory: pytest.TempPathFactory) -> str:
    result = built.build(tmp_path_factory.mktemp("public-site"))
    assert result.code == 0, result.said
    return (result.root / "index.html").as_uri()


@pytest.mark.parametrize("dark", [False, True], ids=["light", "dark"])
def test_install_and_agterm_fit_on_the_first_screen(
    homepage: str, window: OpenWindow, *, dark: bool
) -> None:
    page = window(SCREEN, dark=dark).pages[0]
    page.goto(homepage)
    for part in (
        page.locator(".lead"),
        page.locator(".for"),
        page.locator(".sub"),
        page.locator(".install"),
        page.locator(".needs"),
    ):
        in_screen(part, SCREEN)


@pytest.mark.parametrize("screen", PHONES, ids=[f"{w}x{h}" for w, h in PHONES])
def test_an_install_line_on_a_phone_wraps_only_at_a_space(
    homepage: str, window: OpenWindow, screen: tuple[int, int]
) -> None:
    """At 430 px the browser broke "--scope" after its hyphens, and the reader saw "--" at the end
    of one line and "scope project" on the next (Chromium, 2026-12-05)."""
    page = window(screen, phone=True).pages[0]
    page.goto(homepage)
    for lines in page.evaluate(INSTALL_LINES):
        assert lines, "an install line shows no text"
        # The space of a break stands at the end of one line or at the start of the next.
        for line, after in itertools.pairwise(lines):
            assert line.endswith(" ") or after.startswith(" "), lines


@pytest.mark.parametrize("dark", [False, True], ids=["light", "dark"])
def test_a_phone_reads_where_you_answer_look_and_talk(
    homepage: str, window: OpenWindow, *, dark: bool
) -> None:
    """At 390 px the owner's line stands whole inside the screen's width, with its two links."""
    phone = (390, 844)
    page = window(phone, dark=dark).pages[0]
    page.goto(homepage)
    line = page.locator(".where")
    line.scroll_into_view_if_needed()
    assert " ".join(line.inner_text().split()) == WHERE
    left, _, width, _ = box(line)
    assert 0 <= left < left + width <= phone[0]
    assert line.locator("a").evaluate_all("links => links.map(a => a.textContent)") == [
        "Plannotator",
        "Lem's board",
    ]
    wide = page.evaluate("document.documentElement.scrollWidth")
    assert wide <= phone[0]
