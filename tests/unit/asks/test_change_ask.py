"""A change of a criterion that the owner's help on a breaker led to, and Lem's ask of his one Yes
or No on it, in one write (X004 of the merged list of 2026-12-08, part 3; the owner's ruling of
2026-12-06: one small page, one Yes or No, with the criterion before and after)."""

from typing import TYPE_CHECKING

import pytest

from lem.app.asks import change_ask as change_writes
from lem.app.criteria import approve
from lem.app.decisions import listing
from lem.app.decisions.writing import updated
from lem.model.asks import change_ask
from lem.model.decisions.criterion import Asked
from lem.records.decisions import CriterionChanged
from lem.store import places
from unit.criteria import world

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """A building task with approved criteria, stopped at breaker 1, which the owner's help,
    decision 2, settled."""
    found = world.workspace(tmp_path / "shop")
    world.task(found, status="building")
    path = world.sheet(found, world.FULL)
    approve.approved(found, world.SLUG, approve.Asked(by="owner", path=path))
    updated(found / places.STATE, world.SLUG, world.helped)
    return found


def test_a_change_of_his_help_and_its_one_yes_or_no_are_one_write(
    checkout: Path,
) -> None:
    state = checkout / places.STATE
    was = (listing.changes_of(checkout, world.SLUG).expected or ())[1]
    asked = Asked(
        how="changed",
        number=2,
        was=was,
        now="An order with no gift note shows a dash in its cell.",
        why="the owner's help on breaker 1",
        decision=world.HELP,
    )
    before = world.read(checkout).revision
    after = change_writes.written(state, world.SLUG, asked, typed=False)
    change = after.task.decisions[-1]
    assert isinstance(change, CriterionChanged)
    (ask,) = after.task.asks
    (question,) = ask.questions
    assert (after.revision, world.read(checkout).revision) == (before + 1, before + 1)
    assert (ask.change, question.options, question.recommended) == (
        change.id,
        (change_ask.CONFIRMED, change_ask.REFUSED),
        None,
    )
    stored = (places.task_folder(state, world.SLUG) / ask.path).read_text(
        encoding="utf-8"
    )
    where = [
        stored.find(part)
        for part in (
            "Before: ",
            change_ask.flat(change.was),
            "After: ",
            change_ask.flat(change.now),
        )
    ]
    assert -1 not in where
    assert where == sorted(where)
