"""The site's charts, as Mermaid draws them: from the copy the site serves, with no request to
another host; inside the page's width at three phone widths, a tablet and a computer, with words of
11 px or more; in the page's light or dark look, which a click of the header's switch turns with
no new load; and with the words of each edge on the page's own ground.

Zensical's loader draws each chart into a `div.mermaid` with a closed shadow root. The cases keep
each root as the page makes it (`KEEP_ROOTS`, before the page's own scripts), so that they measure
the drawing the reader sees. The case of the fit and the words' size measures a chart whatever
draws it, Pele's `figure.lem-chart-drawn` too, which drew the site's charts before Mermaid: on
such a site it fails on the fit, not on a wait for Mermaid. The site is built as
`.github/workflows/pages.yml` builds it, once, and served over loopback, as GitHub Pages serves it.
"""

from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

import pytest

from browser.site_server import served
from unit.guides import built

if TYPE_CHECKING:
    from collections.abc import Iterator

    from playwright.sync_api import Page, Route

    from browser.conftest import OpenWindow

# Three iPhone widths, an iPad's and a laptop's, each with its screen's height, as the layout's
# cases take them (test_site_layout.py).
SCREENS = ((375, 812), (390, 844), (430, 932), (768, 1024), (1280, 900))
COMPUTER = (1280, 900)
# The smallest words of a chart on any screen: 11 pt is the smallest text of iOS (Apple's Human
# Interface Guidelines, "Typography"; the plan of 2026-12-05).
LEAST_WORDS_PX = 11
# A box edge that differs by less than this is the same edge (sub-pixel rounding).
SLACK = 0.5
# The pages with a chart, by their path under the docs: each page of the built site that has one
# (test_the_cases_draw_each_page_of_the_site_that_has_a_chart).
CHART_PAGES = ("", "merge/")
# Each shadow root the page attaches, kept beside its host. The root stays closed to the page.
KEEP_ROOTS = """(() => {
  const attach = Element.prototype.attachShadow
  window.lemChartRoots = []
  Element.prototype.attachShadow = function (options) {
    const root = attach.call(this, options)
    if (this.classList.contains('mermaid')) window.lemChartRoots.push([this, root])
    return root
  }
  // Each chart of the page, whatever draws it: its box, where its drawing stands, and where its
  // words are. Mermaid draws into a kept root, its words in .nodeLabel and .edgeLabel; Pele drew
  // into a figure.lem-chart-drawn, its words in text.
  window.lemCharts = () => [
    ...window.lemChartRoots.map(([host, root]) => ({host, scope: root, words: '.nodeLabel, .edgeLabel'})),
    ...[...document.querySelectorAll('figure.lem-chart-drawn')]
      .map(figure => ({host: figure, scope: figure, words: 'text'})),
  ]
})()"""
# Each chart of the page is drawn: no block of a chart is left (pre.mermaid, or Pele's
# pre.lem-chart), and each chart holds a drawing.
DRAWN = """() => window.lemCharts().length > 0
  && !document.querySelector('pre.mermaid, pre.lem-chart')
  && window.lemCharts().every(({scope}) => scope.querySelector('svg'))"""
# What a page's charts are: who drew each, its box and its drawing's box, and its words' height as
# drawn (the size the drawing gives them, times the scale at which the drawing stands in its box).
MEASURE = """() => ({
  width: window.innerWidth,
  document: document.documentElement.scrollWidth,
  charts: window.lemCharts().map(({host, scope, words: where}) => {
    const svg = scope.querySelector('svg')
    const box = r => ({left: r.left, right: r.right})
    const drawn = svg.getBoundingClientRect()
    const scale = drawn.width / svg.viewBox.baseVal.width
    const words = [...scope.querySelectorAll(where)]
      .filter(el => el.textContent.trim())
      .map(el => ({text: el.textContent.trim(), px: parseFloat(getComputedStyle(el).fontSize) * scale}))
    return {
      role: svg.getAttribute('aria-roledescription'),
      host: box(host.getBoundingClientRect()),
      svg: box(drawn),
      words,
    }
  }),
})"""
# The colors of the overview's chart as the page draws them now: its lines, its nodes' words, its
# edges' words, and the page's own background under them.
LOOK = """() => {
  const [, root] = window.lemChartRoots[0]
  const color = (selector, property) => getComputedStyle(root.querySelector(selector))[property]
  return {
    line: color('.flowchart-link', 'stroke'),
    words: color('.nodeLabel', 'color'),
    edge_words: color('.edgeLabel', 'color'),
    ground: getComputedStyle(document.body).backgroundColor,
  }
}"""
# What stands behind the words of each edge of the page's charts: the box Mermaid puts around
# them, their own span, and the page's ground.
EDGE_GROUNDS = """() => {
  const boxes = []
  const words = []
  for (const [, root] of window.lemChartRoots) {
    for (const box of root.querySelectorAll('.edgeLabel .labelBkg')) {
      if (!box.textContent.trim()) continue
      boxes.push(getComputedStyle(box).backgroundColor)
      for (const span of box.querySelectorAll('span.edgeLabel')) {
        words.push(getComputedStyle(span).backgroundColor)
      }
    }
  }
  return {boxes, words, ground: getComputedStyle(document.body).backgroundColor}
}"""
# lem-site.css: lines and edges' words in --lem-dim, nodes' words in --lem-fg, on --lem-bg.
LIGHT = {
    "line": "rgb(98, 97, 94)",
    "words": "rgb(25, 25, 25)",
    "edge_words": "rgb(98, 97, 94)",
    "ground": "rgb(251, 249, 245)",
}
DARK = {
    "line": "rgb(157, 157, 155)",
    "words": "rgb(231, 231, 231)",
    "edge_words": "rgb(157, 157, 155)",
    "ground": "rgb(26, 24, 19)",
}


@pytest.fixture(scope="module")
def site(tmp_path_factory: pytest.TempPathFactory) -> built.Build:
    """The site, built once for the module."""
    result = built.build(tmp_path_factory.mktemp("site-charts"))
    assert result.code == 0, result.said
    return result


@pytest.fixture(scope="module")
def docs(site: built.Build) -> Iterator[str]:
    """The address of the built docs on a loopback server."""
    with served(site.root) as address:
        yield f"{address}docs/"


def drawn(page: Page, address: str) -> None:
    """Open `address` and wait until Mermaid has drawn each chart of it."""
    got = page.goto(address, wait_until="load")
    assert got is not None
    assert got.ok, address
    page.wait_for_function(DRAWN)


def test_the_cases_draw_each_page_of_the_site_that_has_a_chart(
    site: built.Build,
) -> None:
    """A chart on a new page is drawn, measured and turned only when CHART_PAGES names it."""
    with_chart = {
        built.name_of(site.site, page)
        for page in built.pages(site.site)
        if any("mermaid" in kind for kind, _ in built.read(page).blocks)
    }
    assert with_chart == {f"{path}index.html" for path in CHART_PAGES}


def test_the_merge_page_draws_its_chart_with_the_sites_mermaid_and_asks_no_other_host(
    docs: str, window: OpenWindow
) -> None:
    context = window(COMPUTER)
    context.add_init_script(KEEP_ROOTS)
    ours = urlsplit(docs).netloc
    asked: list[str] = []
    elsewhere: list[str] = []

    def through(route: Route) -> None:
        url = route.request.url
        asked.append(url)
        if urlsplit(url).netloc == ours:
            route.continue_()
        else:
            elsewhere.append(url)
            route.abort()

    context.route("**/*", through)
    page = context.pages[0]
    got = page.goto(docs + "merge/", wait_until="load")
    assert got is not None
    assert got.ok
    page.wait_for_load_state("networkidle")
    assert elsewhere == []
    assert docs + "assets/vendor/mermaid.min.js" in asked
    page.wait_for_function(DRAWN)
    found = page.evaluate(MEASURE)
    assert [chart["role"] for chart in found["charts"]] == ["flowchart-v2"]


@pytest.mark.parametrize("path", CHART_PAGES, ids=["overview", "merge"])
@pytest.mark.parametrize("screen", SCREENS, ids=[f"{w}x{h}" for w, h in SCREENS])
def test_each_chart_fits_the_page_and_its_words_are_11_px_or_more(
    docs: str, window: OpenWindow, screen: tuple[int, int], path: str
) -> None:
    width, _ = screen
    context = window(screen, phone=width < 1024)
    context.add_init_script(KEEP_ROOTS)
    page = context.pages[0]
    drawn(page, docs + path)
    found: dict[str, Any] = page.evaluate(MEASURE)
    assert found["document"] <= width, f"the page is {found['document']} px wide"
    assert found["charts"], path
    for chart in found["charts"]:
        host, svg = chart["host"], chart["svg"]
        assert host["left"] >= -SLACK and host["right"] <= width + SLACK, host
        assert svg["left"] >= host["left"] - SLACK, (svg, host)
        assert svg["right"] <= host["right"] + SLACK, (svg, host)
        assert chart["words"], "the chart has no words to measure"
        smallest = min(chart["words"], key=lambda word: word["px"])
        assert smallest["px"] >= LEAST_WORDS_PX, smallest


def test_a_click_of_dark_turns_the_overviews_chart_with_no_new_load(
    docs: str, window: OpenWindow
) -> None:
    context = window(COMPUTER)
    context.add_init_script(KEEP_ROOTS)
    page = context.pages[0]
    drawn(page, docs)
    assert page.evaluate(LOOK) == LIGHT
    page.evaluate("() => { window.lemNoReload = true }")
    header = page.locator("header.md-header")
    header.get_by_role("button", name="dark", exact=True).click()
    page.wait_for_function("() => document.body.dataset.mdColorScheme === 'slate'")
    assert page.evaluate(LOOK) == DARK
    header.get_by_role("button", name="light", exact=True).click()
    page.wait_for_function("() => document.body.dataset.mdColorScheme === 'default'")
    assert page.evaluate(LOOK) == LIGHT
    assert page.evaluate("() => window.lemNoReload === true")


@pytest.mark.parametrize("dark", [False, True], ids=["light", "dark"])
@pytest.mark.parametrize("path", CHART_PAGES, ids=["overview", "merge"])
def test_the_words_of_each_edge_stand_on_the_pages_ground(
    docs: str, window: OpenWindow, path: str, *, dark: bool
) -> None:
    """Each box behind an edge's words is empty, and the words' own ground is the page's, so no
    pale rectangle stands around them (Mermaid 12 fills .labelBkg with its own light gray at half
    its strength, which lem-chart-theme.js empties)."""
    context = window(COMPUTER, dark=dark)
    context.add_init_script(KEEP_ROOTS)
    page = context.pages[0]
    drawn(page, docs + path)
    found: dict[str, Any] = page.evaluate(EDGE_GROUNDS)
    assert found["boxes"], "the chart has no edge with words"
    assert set(found["boxes"]) == {"rgba(0, 0, 0, 0)"}, found["boxes"]
    assert set(found["words"]) == {found["ground"]}, found
