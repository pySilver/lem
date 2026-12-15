"""The afternoon's backlog as the Backlog view shows it: the filter that the page's address
names, over the items of the backlog folder alone, never an old proposal file of the state
folder's backlog (`docs/plans/2026-12-14-backlog-counts-only-its-folder.md`, criterion 1).

`lay` writes the items and three old proposal files, not the code they name: each case writes
`invoice/footer.py`, `AGENTS.md` and `tests/test_export.py` as `main`'s showcase did, so that
every place an item names is still there.
"""

from dataclasses import replace
from typing import TYPE_CHECKING

from fixtures.board.beside import BACKLOG
from fixtures.board.moments import BASE, NOW
from lem.board.views.backlog import view
from lem.board.views.backlog.read import read
from lem.board.views.backlog.wanted import Wanted, wanted
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.world import World

# The code the afternoon's items name, as `main`'s showcase writes it.
CODE = (
    ("invoice/footer.py", "def footer(order):\n    return order.shop.address\n"),
    ("AGENTS.md", "# The shop\n\nRun `make test` and `make lint` before a commit.\n"),
    ("tests/test_export.py", "def test_monthly():\n    assert True\n"),
)


def laid(folder: Path) -> World:
    """The afternoon with its backlog read, the code its items name written."""
    seen = world(folder)
    checkout = folder / "shop"
    for name, body in CODE:
        path = checkout / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    shelved = read(checkout, seen.place, NOW)
    return replace(seen, backlog=shelved)


def test_the_filter_of_the_address_turns_its_chip_on_and_a_second_press_off(
    tmp_path: Path,
) -> None:
    seen = laid(tmp_path)
    shown = view.backlog(seen, wanted({"worth": ["yes"], "q": [" footer "]}))
    chips = {(chip.key, chip.shown): chip for chip in shown.filters}
    assert shown.query == "footer"
    assert not shown.every.on
    assert chips["worth", "yes"].on
    assert chips["worth", "yes"].href == f"{BASE}/backlog?q=footer"
    assert chips["worth", "later"].href == f"{BASE}/backlog?q=footer&worth=later"
    # every item stays: the page's controller hides those the filter leaves out
    assert sum(len(shelf.entries) for shelf in shown.shelves) == len(BACKLOG)
    # a value the filter does not know is no filter
    assert wanted({"worth": ["maybe"], "only": ["old"]}) == Wanted()
