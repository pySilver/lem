"""Hold the Progress card of a task's panel at three phone widths and on a computer: on a panel
520 px wide or less the ring stands at the top and each step has a line of its own, with the marks
of the row and a line from dot to dot; a wider panel keeps the ring at the left and the steps in
one row only where every name and note of the row fits, and takes the column below that width.

On a phone the eight steps of a task stood in one row, about 41 px each, and their names ran into
each other ("InvestigatiCriteriaPlanBuild" in the owner's picture of 2026-12-07); on the default
panel of a 1440 px screen they did too ("InvestigationCriteriaPlan"). The cases read the boxes of
the card's text and the computed style of its dots, not a picture, so that a change of a font or
of a fixture's words moves no case. A case sets the panel's width as the board's grip does, by
`--pw` on `#stage`.
"""

from itertools import pairwise
from typing import TYPE_CHECKING

import pytest

from browser.board_ui import visit
from browser.chromium import DESKTOP, PHONE
from browser.server import serve
from fixtures.board import eight_steps
from fixtures.board.working import COUPON

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from playwright.sync_api import Page

    from browser.conftest import OpenWindow
    from browser.server import Board

# The widths of a phone (`test_kept.SCREENS`): its two ends and the one of the owner's picture.
PHONES = ((375, 812), PHONE, (430, 932))
# The widest panel that takes the column: the container rule on `.panel` in `board.css`.
NARROW = 520
EIGHT = (
    ("Investigation", "The cause"),
    ("Criteria", None),
    ("Plan", None),
    ("Build", "task 2 of 3"),
    ("Checks", None),
    ("Review", None),
    ("Proposed", None),
    ("Landed", None),
)
FIVE = (
    ("Change", None),
    ("Checks", None),
    ("Review", None),
    ("Proposed", None),
    ("Landed", None),
)
# Half a pixel of slack: a layout on a fractional scale rounds an edge by that much.
SLACK = 0.5
# What the Progress card draws: the panel's width, the ring and its words, each step with its
# classes, its box, its dot, the line before it (`::before`) and the computed colors of its marks,
# and every line of text of the card above its numbers with the boxes of the dots.
CARD = r"""() => {
  const box = node => {
    const rect = node.getBoundingClientRect()
    return {top: rect.top, left: rect.left, right: rect.right, bottom: rect.bottom,
            width: rect.width, height: rect.height}
  }
  const lines = node => {
    const range = document.createRange()
    range.selectNodeContents(node)
    return [...range.getClientRects()].filter(rect => rect.width >= 1 && rect.height >= 1)
      .map(rect => ({top: rect.top, left: rect.left, right: rect.right, bottom: rect.bottom}))
  }
  const card = document.querySelector('#progress')
  const ring = card.querySelector('.ring-wrap')
  const steps = [...card.querySelectorAll('.phase')].map(step => {
    const name = step.querySelector('b')
    const note = step.querySelector('small')
    const dot = step.querySelector('i')
    const line = getComputedStyle(step, '::before')
    const stepBox = box(step)
    return {
      name: name.textContent,
      note: note ? note.textContent : null,
      classes: [...step.classList].filter(each => each !== 'phase'),
      box: stepBox,
      dot: box(dot),
      nameLines: lines(name),
      noteLines: note ? lines(note) : [],
      line: {
        display: line.display,
        top: stepBox.top + parseFloat(line.top),
        left: stepBox.left + parseFloat(line.left),
        width: parseFloat(line.width),
        height: parseFloat(line.height),
        color: line.backgroundColor,
      },
      marks: {
        text: getComputedStyle(step).color,
        weight: getComputedStyle(step).fontWeight,
        fill: getComputedStyle(dot).backgroundColor,
        border: getComputedStyle(dot).borderColor,
      },
    }
  })
  const texts = []
  const walker = document.createTreeWalker(card.querySelector('.prog'), NodeFilter.SHOW_TEXT)
  for (let text = walker.nextNode(); text; text = walker.nextNode()) {
    if (!text.data.trim() || text.parentElement.closest('.stats, svg')) continue
    for (const rect of lines(text)) texts.push({text: text.data.trim(), ...rect})
  }
  return {
    panel: card.closest('.panel').getBoundingClientRect().width,
    card: box(card),
    ring: getComputedStyle(ring).display === 'none' ? null : box(ring),
    big: ring.querySelector('.ring-center b').textContent,
    small: ring.querySelector('.ring-center span').textContent,
    current: ring.querySelector('circle.cur') !== null,
    steps,
    texts,
    dots: steps.map(step => ({text: `the dot of ${step.name}`, ...step.dot})),
  }
}"""
WIDEN = """width => {
  document.getElementById('stage').style.setProperty('--pw', `${width}px`)
  return document.body.offsetWidth
}"""
STAGE = "Math.floor(document.getElementById('stage').getBoundingClientRect().width)"
# The room the stage keeps beside the panel, and the narrowest panel (`--pw-now` in `board.css`).
BESIDE, NARROWEST = 264, 380
# The step of the walk over the panel's widths, in px.
STEP = 10


@pytest.fixture
def board(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Board]:
    """The afternoon, and beside it the task with all eight steps."""
    with serve(tmp_path, monkeypatch, eight_steps.lay) as running:
        yield running


def opened(
    window: OpenWindow, board: Board, slug: str, screen: tuple[int, int]
) -> Page:
    """The panel of task `slug` at `screen`, with its animations still."""
    page: Page = window(screen, phone=screen != DESKTOP).pages[0]
    page.emulate_media(reduced_motion="reduce")
    visit(page, board.task(slug), "#progress")
    return page


def card_of(
    window: OpenWindow, board: Board, slug: str, screen: tuple[int, int]
) -> dict:
    """What the Progress card of task `slug` draws at `screen`."""
    return opened(window, board, slug, screen).evaluate(CARD)


def widened(page: Page, width: int) -> dict:
    """What the Progress card draws once the panel asks for `width` px, as the grip asks: `--pw`
    on `#stage`. The board keeps the panel from 380 px to the stage's width less 264 px."""
    page.evaluate(WIDEN, width)
    return page.evaluate(CARD)


def widest(page: Page) -> int:
    """The widest panel the stage gives: its width less the 264 px it keeps beside the panel
    (`--pw-now` in `board.css`)."""
    return page.evaluate(STAGE) - BESIDE


def crossed(one: dict, other: dict) -> bool:
    """Whether two boxes cover each other by more than the slack."""
    return (
        min(one["right"], other["right"]) - max(one["left"], other["left"]) > SLACK
        and min(one["bottom"], other["bottom"]) - max(one["top"], other["top"]) > SLACK
    )


def overlaps(card: dict) -> list[str]:
    """Each pair of the card's texts and dots whose boxes cover each other."""
    shown = card["texts"] + card["dots"]
    return [
        f"{one['text']!r} covers {other['text']!r}"
        for index, one in enumerate(shown)
        for other in shown[index + 1 :]
        if one["text"] != other["text"] and crossed(one, other)
    ]


def steps_of(card: dict) -> tuple[tuple[str, str | None], ...]:
    return tuple((step["name"], step["note"]) for step in card["steps"])


def assert_column(card: dict, where: str) -> None:
    """The ring at the top of the card, then one step on each line, each text whole and on one
    line, and no text over another text or a dot."""
    steps = card["steps"]
    assert card["ring"] is not None, f"{where}: the ring is hidden"
    assert card["ring"]["bottom"] <= steps[0]["box"]["top"] + SLACK, (
        f"{where}: the ring does not stand over the first step"
    )
    for above, below in pairwise(steps):
        assert below["box"]["top"] >= above["box"]["bottom"] - SLACK, (
            f"{where}: {below['name']} does not stand under {above['name']}"
        )
    assert_whole(card, where)


def assert_row(card: dict, where: str) -> None:
    """The ring at the left of the steps, every step's top on one line, each text whole and on
    one line, and no text over another text or a dot."""
    steps = card["steps"]
    assert card["ring"] is not None, f"{where}: the ring is hidden"
    assert card["ring"]["right"] <= steps[0]["box"]["left"], where
    assert {round(step["box"]["top"]) for step in steps} == {
        round(steps[0]["box"]["top"])
    }, f"{where}: the steps are not in one row"
    for before, after in pairwise(steps):
        assert after["dot"]["left"] > before["dot"]["right"], where
    assert_whole(card, where)


def assert_whole(card: dict, where: str) -> None:
    """Each name and note on one line inside the card, and no text over another text or a
    dot."""
    for step in card["steps"]:
        assert len(step["nameLines"]) == 1, f"{where}: {step['name']} breaks"
        if step["note"]:
            assert len(step["noteLines"]) == 1, f"{where}: {step['note']} breaks"
        for text in step["nameLines"] + step["noteLines"]:
            assert card["card"]["left"] <= text["left"], where
            assert text["right"] <= card["card"]["right"], (
                f"{where}: {step['name']} runs out of the card"
            )
    assert not overlaps(card), f"{where}: {overlaps(card)}"


def in_a_column(card: dict) -> bool:
    """Whether the second step stands under the first, as in the column."""
    first, second = card["steps"][:2]
    return second["box"]["top"] >= first["box"]["bottom"] - SLACK


def test_a_narrow_panel_shows_the_ring_over_one_line_for_each_step(
    board: Board, window: OpenWindow
) -> None:
    for screen in PHONES:
        card = card_of(window, board, eight_steps.SLUG, screen)
        assert card["panel"] <= NARROW, screen
        assert steps_of(card) == EIGHT, screen
        assert (card["big"], card["small"]) == ("1/3", "plan tasks"), screen
        assert_column(card, f"{screen}")


def test_the_column_keeps_the_marks_of_the_row_and_a_line_from_dot_to_dot(
    board: Board, window: OpenWindow
) -> None:
    wide = card_of(window, board, eight_steps.SLUG, DESKTOP)
    for screen in PHONES:
        card = card_of(window, board, eight_steps.SLUG, screen)
        steps = card["steps"]
        classes = [step["classes"] for step in steps]
        assert classes == [["past"]] * 3 + [["cur"]] + [[]] * 4, screen
        for step, row in zip(steps, wide["steps"], strict=True):
            assert step["marks"] == row["marks"], f"{screen}: {step['name']}"
            assert step["line"]["color"] == row["line"]["color"], (
                f"{screen}: {step['name']}"
            )
        for step, after in pairwise(steps):
            line, dot = step["line"], step["dot"]
            where = f"{screen}: the line under {step['name']}"
            assert line["display"] != "none", where
            assert line["height"] > line["width"] > 0, where
            assert dot["left"] <= line["left"] <= dot["right"] - line["width"], where
            assert line["top"] >= dot["bottom"] - SLACK, where
            assert line["top"] + line["height"] >= after["dot"]["top"] - SLACK, where
            assert line["top"] + line["height"] <= after["dot"]["bottom"], where
        assert steps[-1]["line"]["display"] == "none", screen


def test_the_default_panel_of_a_computer_shows_the_column_for_eight_steps(
    board: Board, window: OpenWindow
) -> None:
    card = card_of(window, board, eight_steps.SLUG, DESKTOP)
    assert card["panel"] > NARROW
    assert steps_of(card) == EIGHT
    assert_column(card, f"the default panel of {DESKTOP}, {card['panel']} px")


def test_a_panel_wide_enough_for_the_row_keeps_the_ring_at_the_left_and_the_steps_in_one_row(
    board: Board, window: OpenWindow
) -> None:
    page = opened(window, board, eight_steps.SLUG, DESKTOP)
    card = widened(page, widest(page))
    assert steps_of(card) == EIGHT
    assert_row(card, f"a panel of {card['panel']} px on {DESKTOP}")


def test_at_every_panel_width_the_steps_stand_in_a_column_or_in_a_row_where_each_name_fits(
    board: Board, window: OpenWindow
) -> None:
    for slug, steps in ((eight_steps.SLUG, EIGHT), (COUPON.task.slug, FIVE)):
        page = opened(window, board, slug, DESKTOP)
        most = widest(page)
        shapes = set()
        for width in (*range(NARROWEST, most, STEP), most):
            card = widened(page, width)
            where = f"{slug}, a panel of {card['panel']} px"
            assert steps_of(card) == steps, where
            if in_a_column(card):
                assert_column(card, where)
            else:
                assert_row(card, where)
            shapes.add(in_a_column(card))
        assert shapes == {True, False}, f"{slug}: one shape at every width"


def test_a_task_with_fewer_steps_takes_the_same_column(
    board: Board, window: OpenWindow
) -> None:
    card = card_of(window, board, COUPON.task.slug, PHONES[0])
    assert card["panel"] <= NARROW
    assert steps_of(card) == FIVE
    assert [step["classes"] for step in card["steps"]] == [["past"], ["cur"]] + [[]] * 3
    assert (card["big"], card["small"], card["current"]) == ("–", "plan tasks", False)
    assert_column(card, f"{PHONES[0]}")
