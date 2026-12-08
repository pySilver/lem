"""The afternoon's backlog as the views read it and show it: the Backlog view, its keys, its
rows of the search, and the count on the Backlog key, each the fixture of
`tests/fixtures/board/`.

`lay` writes the items and the reviewer's items, not the code they name: each case writes
`invoice/footer.py`, `AGENTS.md` and `tests/test_export.py` as `main`'s showcase did, so that
every place an item names is still there.
"""

from dataclasses import replace
from typing import TYPE_CHECKING

from msgspec import structs

from fixtures.board.frame import SEARCH
from fixtures.board.moments import BASE, NOW
from fixtures.board.shelves import BACKLOG, KEYS
from lem.board import prefs
from lem.board.views import pages
from lem.board.views.backlog import groups, holds, search, view
from lem.board.views.backlog.read import REVIEWER, read
from lem.board.views.backlog.wanted import Wanted, wanted
from lem.board.views.backlog_read import Entry, Shelved
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.world import World

QUERY = "docs/backlog/export-in-one-query.md"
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


def records_of(seen: World) -> tuple:
    return tuple(each.record for each in seen.tasks)


def laid_with_declined(folder: Path) -> World:
    """The afternoon with a declined item in the backlog folder as well."""
    seen = laid(folder)
    assert seen.backlog is not None
    declined = Entry(path="docs/backlog/declined.md", key="declined", worth="no")
    return replace(
        seen,
        backlog=structs.replace(
            seen.backlog, entries=(*seen.backlog.entries, declined)
        ),
    )


def test_the_afternoon_s_backlog_is_the_reviewer_s_items_then_the_items_by_worth(
    tmp_path: Path,
) -> None:
    """The fixture's view: the reviewer's undecided item, then the one the parked task holds,
    then Worth doing, Later, and the refuted proposal under Decided against."""
    seen = laid(tmp_path)
    assert view.backlog(seen, Wanted()) == BACKLOG
    assert view.KEYS == KEYS


def test_each_backlog_item_gives_only_the_lines_its_place_and_holder_allow(
    tmp_path: Path,
) -> None:
    seen = laid(tmp_path)
    found = view.backlog(seen, Wanted())
    reviewer = next(shelf for shelf in found.shelves if shelf.key == "reviewer")
    undecided, held = reviewer.entries
    path = f"{REVIEWER}/{undecided.key.removeprefix('-')}.md"
    assert undecided.holds.typed == f"/lem new {path}"
    assert undecided.holds.drop == f"lem proposals drop {path}"
    assert held.holds.held_by and held.holds.held_by.label in held.holds.held_by.href
    held_path = f"{REVIEWER}/{held.key.removeprefix('-')}.md"
    assert (held.holds.typed, held.holds.drop) == (f"/lem new {held_path}", None)
    no = next(shelf for shelf in found.shelves if shelf.name == "Decided against")
    (refuted,) = no.entries
    assert refuted.holds.drop is None
    assert refuted.body and "Decided against:" in refuted.body.text
    tracked = next(
        entry
        for shelf in found.shelves
        for entry in shelf.entries
        if entry.key == "export-in-one-query"
    )
    assert tracked.holds.typed == f"/lem new {QUERY}"
    assert tracked.holds.drop is None
    made = pages.page(seen)
    key = next(button for button in made.frame.sidebar.views if button.key == "backlog")
    assert key.count == 4


def test_the_search_lists_the_afternoon_s_items_in_the_order_of_the_view(
    tmp_path: Path,
) -> None:
    """The item rows of the fixture's search (`main`'s
    `test_board_model.py` Search.test_criterion_4_the_order_..._then_the_backlog_by_worth,
    the backlog's part): the reviewer's undecided item, the held one, then by worth."""
    seen = laid(tmp_path)
    items = tuple(row for row in SEARCH.rows if row.kind == "item")
    assert search.search_rows(seen.backlog, records_of(seen), BASE) == items


def test_the_backlog_key_counts_all_items_except_those_decided_against(
    tmp_path: Path,
) -> None:
    made = pages.page(laid_with_declined(tmp_path))
    key = next(button for button in made.frame.sidebar.views if button.key == "backlog")
    assert key.count == 4


def test_the_backlog_summary_leaves_decided_items_to_their_group(
    tmp_path: Path,
) -> None:
    shown = view.backlog(laid_with_declined(tmp_path), Wanted())
    chip = next(chip for chip in shown.filters if chip.shown == "no")
    assert chip.count == 2
    assert len(next(shelf for shelf in shown.shelves if shelf.key == "no").entries) == 2
    assert shown.every.count == 6
    assert shown.summary == (
        "2 items in docs/backlog · 2 of the reviewer in .lem/state/backlog, 1 undecided · "
        "read 16:00"
    )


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
    assert sum(len(shelf.entries) for shelf in shown.shelves) == 5
    # a value the filter does not know is no filter
    assert wanted({"worth": ["maybe"], "only": ["old"]}) == Wanted()


def test_an_old_address_of_the_chip_not_committed_draws_the_whole_backlog(
    tmp_path: Path,
) -> None:
    """`?only=new`, the chip Not committed that a link or a bookmark may still name, is no
    filter: every item stays, and no chip of the filter is on or says `new`."""
    seen = laid(tmp_path)
    assert wanted({"only": ["new"]}) == Wanted()
    shown = view.backlog(seen, wanted({"only": ["new"]}))
    assert shown.every.on
    assert not any(chip.on or chip.shown == "new" for chip in shown.filters)
    assert sum(len(shelf.entries) for shelf in shown.shelves) == 5
    assert shown == view.backlog(seen, Wanted())


def test_only_a_reviewer_s_item_says_who_added_it(tmp_path: Path) -> None:
    shown = view.backlog(laid(tmp_path), Wanted())
    entries = {entry.key: entry for shelf in shown.shelves for entry in shelf.entries}
    assert entries["invoice-footer-wraps"].added is None
    receipt = entries["-read-the-receipt-s-total-by-its-label"].added
    assert receipt is not None
    assert receipt.said == (
        "added by the reviewer of the proposals of the night, the retro and the scan on "
        "2026-11-25"
    )


def test_a_page_away_from_the_mac_gives_the_same_lines_to_copy(
    tmp_path: Path,
) -> None:
    seen = laid(tmp_path)
    away = replace(seen, viewer=structs.replace(seen.viewer, local=False))
    shown = view.backlog(away, Wanted())
    receipt = shown.shelves[0].entries[0].holds
    path = ".lem/state/backlog/read-the-receipt-s-total-by-its-label.md"
    assert (receipt.typed, receipt.drop) == (
        f"/lem new {path}",
        f"lem proposals drop {path}",
    )
    assert receipt.note == holds.WAITS


def test_with_no_read_the_view_says_so_and_the_key_counts_nothing(
    tmp_path: Path,
) -> None:
    seen = replace(world(tmp_path), backlog=None)
    shown = view.backlog(seen, Wanted())
    assert shown.empty == "The backlog was not read: the status bar says why."
    assert shown.shelves == ()
    assert groups.undecided(None, records_of(seen)) is None
    assert search.search_rows(None, records_of(seen), BASE) == ()


def test_an_empty_backlog_names_the_scan_beside_the_night_and_the_retro() -> None:
    shelved = Shelved(folder="docs/backlog", reviewer=REVIEWER, read=NOW)
    assert view.empty_of(shelved) == (
        f"No item in docs/backlog or {REVIEWER}. The polish pass of a landing files items, "
        "/backlog adds one, and the reviewer of the proposals of the night, the retro and the "
        "scan writes its own."
    )


def entry_at(path: str, *, reviewer: bool = False, worth: str = "later") -> Entry:
    """An item read at `path`, as the read names it."""
    stem = path.rsplit("/", 1)[-1].removesuffix(".md")
    return Entry(
        path=path, key=f"-{stem}" if reviewer else stem, reviewer=reviewer, worth=worth
    )


def test_an_item_whose_name_has_a_space_or_a_quote_gets_both_lines_to_copy(
    tmp_path: Path,
) -> None:
    """Criterion 11 and decision 10: every item has the start line, also one whose name has
    a character the shell splits on or reads; the start line keeps the path as it is, which
    `lem task open` takes whole, and the drop line, a line of the shell, quotes it."""
    viewer = laid(tmp_path).viewer
    spaced = "docs/backlog/fix special cases.md"
    folder = holds.holds_of(viewer, entry_at(spaced), None)
    assert (folder.typed, folder.drop) == (f"/lem new {spaced}", None)
    quoted = ".lem/state/backlog/the owner's receipt.md"
    reviewers = holds.holds_of(viewer, entry_at(quoted, reviewer=True), None)
    assert reviewers.typed == f"/lem new {quoted}"
    assert reviewers.drop == (
        "lem proposals drop '.lem/state/backlog/the owner'\"'\"'s receipt.md'"
    )
    plain = ".lem/state/backlog/read-the-total.md"
    kept = holds.holds_of(viewer, entry_at(plain, reviewer=True), None)
    assert kept.drop == f"lem proposals drop {plain}"


def test_a_held_item_keeps_its_task_and_gets_the_start_line_too(
    tmp_path: Path,
) -> None:
    """Decision 7: a held item has the start line beside its task's link; run, Lem refuses
    it with that task's name."""
    seen = laid(tmp_path)
    found = view.backlog(seen, Wanted())
    entries = {entry.key: entry for shelf in found.shelves for entry in shelf.entries}
    held = entries["-the-export-s-check-fails-by-chance"]
    assert held.holds.held_by is not None
    assert held.holds.typed == (
        "/lem new .lem/state/backlog/the-export-s-check-fails-by-chance.md"
    )
    assert held.path == ".lem/state/backlog/the-export-s-check-fails-by-chance.md"
    assert (
        entries["invoice-footer-wraps"].path == "docs/backlog/invoice-footer-wraps.md"
    )


def test_the_reviewers_items_and_worth_doing_open_first_and_the_others_fold(
    tmp_path: Path,
) -> None:
    """Criterion 12: on a device where the owner never opened or folded a group, the
    reviewer's items and Worth doing open, and Later and Decided against are folded."""
    found = view.backlog(laid(tmp_path), Wanted())
    drawn = {shelf.key: (shelf.opens_first, shelf.opened) for shelf in found.shelves}
    assert drawn == {
        "reviewer": (True, True),
        "yes": (True, True),
        "later": (False, False),
        "no": (False, False),
    }


def test_a_group_the_owner_opened_or_folded_is_drawn_as_he_left_it(
    tmp_path: Path,
) -> None:
    """Criterion 12: a group he opens or folds stays so on his device: the cookie names it,
    and the page draws it so, whatever it opens as first."""
    seen = laid(tmp_path)
    viewer = structs.replace(
        seen.viewer, shelves_open=("no", "later"), shelves_shut=("yes",)
    )
    found = view.backlog(replace(seen, viewer=viewer), Wanted())
    drawn = {shelf.key: (shelf.opens_first, shelf.opened) for shelf in found.shelves}
    assert drawn == {
        "reviewer": (True, True),
        "yes": (True, False),
        "later": (False, True),
        "no": (False, True),
    }


def test_the_cookie_names_each_group_the_backlog_draws() -> None:
    """The cookie's keys of the groups are the view's own, so that no fold names a group the
    page does not draw."""
    keys = {groups.REVIEWER, *(group.key for group in groups.BY_WORTH)}
    assert set(prefs.SHELVES) == keys
