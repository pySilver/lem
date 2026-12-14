"""The afternoon's backlog as the Backlog view shows it: the filter that the page's address
names, and the items it lists: those of the backlog folder and each one the owner's Keep wrote,
never an old proposal file of the state folder's backlog
(`docs/plans/2026-12-14-backlog-counts-only-its-folder.md`, criterion 1).

`lay` writes the items and three old proposal files, not the code they name: each case writes
`invoice/footer.py`, `AGENTS.md` and `tests/test_export.py` as `main`'s showcase did, so that
every place an item names is still there.
"""

from dataclasses import replace
from typing import TYPE_CHECKING

from fixtures.board.beside import BACKLOG
from fixtures.board.moments import BASE, NOW
from lem.addons.proposals import review_findings, review_keep
from lem.board.views.backlog import kept, view
from lem.board.views.backlog.read import read
from lem.board.views.backlog.wanted import Wanted, wanted
from lem.board.views.frame import backlogged
from lem.store import places, reviewer_items
from unit.addons.flow.test_repository_review import MON, TUE, Lem
from unit.addons.flow.test_review_keep import (
    TWO_MESSAGES,
    passed_path,
    reviewed_on_monday,
)
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.backlog import Backlog
    from lem.board.views.world import World

# The code the afternoon's items name, as `main`'s showcase writes it.
CODE = (
    ("invoice/footer.py", "def footer(order):\n    return order.shop.address\n"),
    ("AGENTS.md", "# The shop\n\nRun `make test` and `make lint` before a commit.\n"),
    ("tests/test_export.py", "def test_monthly():\n    assert True\n"),
)
# The items of the afternoon's backlog folder, by their path from the checkout.
FILED = frozenset(name for name, _ in BACKLOG)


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


def placed(shown: Backlog) -> set[tuple[str, str]]:
    """Each item of the view with the key of its group."""
    return {(shelf.key, one.path) for shelf in shown.shelves for one in shelf.entries}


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
    assert sum(len(shelf.entries) for shelf in shown.shelves) == len(FILED)
    # a value the filter does not know is no filter
    assert wanted({"worth": ["maybe"], "only": ["old"]}) == Wanted()


def test_the_page_lists_the_backlog_folder_and_the_item_his_keep_wrote_and_no_old_file(
    tmp_path: Path,
) -> None:
    seen = laid(tmp_path)
    checkout = tmp_path / "shop"
    shelf = kept.Shelf()

    first = replace(seen, backlog=shelf.read(checkout, seen.place, NOW))
    shown = view.backlog(first, Wanted())

    # The three old proposal files of `.lem/state/backlog` are no item, no count and no row.
    assert {path for _, path in placed(shown)} == FILED
    assert shown.every.count == len(FILED)
    assert sum(chip.count for chip in shown.filters if chip.key == "worth") == len(
        FILED
    )
    assert len(backlogged.beside(first).entries) == len(FILED)

    # The owner keeps a finding of the next review: his Keep writes its item, and the
    # board, which keeps its read between pages, shows it at the next page.
    lem = Lem(tmp_path / "review")
    lem.checkout = checkout
    lem.state = places.state_of(checkout)
    keys = reviewed_on_monday(lem, "retro", (TWO_MESSAGES,))
    (name,) = (one.name for one in review_findings.open_of(lem.state))
    with reviewer_items.held(lem.state):
        why = review_keep.kept(
            lem.state, name, review_keep.Answer(pick=keys[0], review=MON), TUE
        )
    assert why is None
    written = reviewer_items.file_of(lem.state, passed_path(lem, name))
    item = written.relative_to(checkout).as_posix()

    after = replace(seen, backlog=shelf.read(checkout, seen.place, NOW))
    again = view.backlog(after, Wanted())

    assert {path for _, path in placed(again)} == FILED | {item}
    assert ("later", item) in placed(again)
    assert again.every.count == len(FILED) + 1
    assert len(backlogged.beside(after).entries) == len(FILED) + 1
