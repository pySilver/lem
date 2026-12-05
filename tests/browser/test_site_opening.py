"""The landing page's first screen, in both palettes."""

from typing import TYPE_CHECKING

import pytest

from browser.board_ui import box, in_screen
from unit.guides import built
from unit.guides.test_guides import WHERE

if TYPE_CHECKING:
    from browser.conftest import OpenWindow

# The first screen of the site on main (tests/test-site.sh).
SCREEN = (1280, 800)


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
