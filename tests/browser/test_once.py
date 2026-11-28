"""Each act and each link of the board shows once in the card, the row or the bar that holds it,
and a task's panel shows each once in all (criterion 10 of the board's views, tight like Linear):
the demo afternoon's four views and the panel of each of its tasks, at a computer's width and a
phone's."""

from typing import TYPE_CHECKING

import pytest

from browser.board_ui import WAIT, visit
from browser.chromium import DESKTOP, PHONE
from browser.test_kept import SETTLED
from fixtures.board import beside
from fixtures.board.moments import NOW

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from browser.conftest import OpenWindow
    from browser.server import Board

VIEWS = (
    ("/", "#kanban"),
    ("/waits", "#waits-list"),
    ("/backlog", "#backlog"),
    ("/activity", "#stage"),
)
# What holds acts the owner sees at one time: a card, a row of "Waits for you" or of the backlog,
# the push row, a bar, the sidebar, the status line, and a task's panel as a whole.
HOLDERS = (
    "article.tc, .wrow, .wstack, .bl-item, .push, .bar, .mbar, .side, .status, #panel"
)
# Each holder that shows two acts or links of one name and one target, as `[holder, name,
# target, places]`, each place the nearest element of an act's parent that has an id or a class.
# An act is a visible link, button or summary; its target is where a link goes, what a button
# posts or opens (its form's action, its own `formaction`, its name and value) and the
# controller's act it starts with its parameters and values. A link that is a run of a sentence's
# text counts as well: the owner reads it there.
TWICE = r"""(holders) => {
  const shown = node => node.getClientRects().length &&
    getComputedStyle(node).visibility !== 'hidden' && !node.closest('[hidden]')
  const name = node => (node.getAttribute('aria-label') || node.textContent || '')
    .replace(/\s+/g, ' ').trim()
  const target = node => {
    if (node.localName === 'a') return `link ${node.getAttribute('href')}`
    if (node.localName === 'summary') return `fold ${node.parentElement.id}`
    const params = [...node.attributes].filter(at => at.name.startsWith('data-') &&
      (at.name.endsWith('-param') || at.name.endsWith('-value')))
      .map(at => `${at.name}=${at.value}`)
    const form = node.form
    const action = node.getAttribute('formaction') || (form ? form.getAttribute('action') : '')
    return [`button ${action || ''}`, node.getAttribute('data-action') || '',
            node.name ? `${node.name}=${node.value}` : '', ...params].join(' ')
  }
  const found = []
  for (const holder of document.querySelectorAll(holders)) {
    if (!shown(holder)) continue
    const named = holder.id ? `#${holder.id}` : holder.className.split(/\s+/)[0]
    const places = new Map()
    for (const node of holder.querySelectorAll('a[href], button, summary')) {
      if (node.ownerSVGElement || !shown(node)) continue
      const key = `${name(node)}\u0000${target(node)}`
      const place = node.parentElement.closest('[id], [class]')
      const at = place.id ? `#${place.id}` : `.${place.className.split(/\s+/)[0]}`
      places.set(key, [...(places.get(key) || []), at])
    }
    for (const [key, at] of places) {
      if (at.length < 2) continue
      const [label, aim] = key.split('\u0000')
      found.push([named, label, aim, at])
    }
  }
  return found
}"""


def twice_on(page: Page, url: str, ready: str) -> list[list]:
    visit(page, url, ready)
    page.wait_for_function(SETTLED)
    return page.evaluate(TWICE, HOLDERS)


@pytest.mark.parametrize("screen", (DESKTOP, PHONE), ids=("desktop", "phone"))
def test_each_act_and_link_shows_once_in_its_card_row_bar_and_panel(
    board: Board, window: OpenWindow, screen: tuple[int, int]
) -> None:
    page = window(screen, phone=screen == PHONE).pages[0]
    page.set_default_timeout(WAIT)
    page.clock.set_fixed_time(NOW)
    found = {}
    for tail, ready in VIEWS:
        found[tail] = twice_on(page, f"{board.url}{tail}", ready)
    for record in beside.RECORDS:
        slug = record.task.slug
        found[slug] = twice_on(page, board.task(slug), "#panel")
    twice = {place: shown for place, shown in found.items() if shown}
    assert not twice, (
        f"These show an act or a link twice (holder, name, target, places): {twice}"
    )
