"""The owner's note on a proposal of the night's told file shows on that proposal's item in the
board's Backlog view (the plan of 2026-12-05, task 6; criterion 8, its step 3), and the item
stays undecided, with his start and his drop as before."""

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from fixtures.board.moments import NOW
from lem.addons.proposals import notes_open, noting
from lem.board.views.backlog import view
from lem.board.views.backlog.read import read
from lem.board.views.backlog.wanted import Wanted
from lem.store import places
from unit.addons.flow.told import FETCH, SPLIT, noted_on_second, told_night
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path


def test_criterion_8_the_backlog_shows_his_note_on_the_item_of_proposal_2(
    tmp_path: Path,
) -> None:
    seen = world(tmp_path)
    checkout = tmp_path / "shop"
    state = places.state_of(checkout)
    owners = told_night(checkout, state)
    noted_on_second(state, owners)
    noting.imported(state, notes_open.opened(state), owners, date(2026, 12, 8))

    shelved = read(checkout, seen.place, NOW)
    found = view.backlog(replace(seen, backlog=shelved), Wanted())

    reviewer = next(shelf for shelf in found.shelves if shelf.key == "reviewer")
    key = f"-{FETCH.removesuffix('.md')}"
    (entry,) = (one for one in reviewer.entries if one.key == key)
    assert entry.body is not None
    assert "## The owner's notes" in entry.body.text
    assert f"> {SPLIT}" in entry.body.text
    path = f".lem/state/backlog/{FETCH}"
    assert entry.holds.typed == f"/lem new {path}"
    assert entry.holds.drop == f"lem proposals drop {path}"
