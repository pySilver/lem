"""A task begun two releases back stops at each `lem criteria` command that writes its record,
with the hold `release` and the message of the way on, as every other command that acts on a
named task does (`app/tasks/release.py`); a command that only shows reads it with no stop, as
`lem task show` does."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.command import lem
from fakes.records import record
from lem.app.criteria import (
    approve,
    change,
    grill_done,
    grill_start,
    grill_wait,
    grilled,
    marks,
    persona,
    show,
    skipping,
    typed,
)
from lem.kernel.errors import Refusal
from lem.records.holds import ReleaseHold
from lem.records.task import Shape
from lem.store import places, tasks
from unit.criteria import world

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

# A release older than the release before any Lem that runs this case.
OLD = "0.1.0"
SHAPE = Shape(type="feat", why="a column", track="full", then="interview")

type Call = Callable[[Path, Path], object]

WRITES: dict[str, Call] = {
    "approve": lambda checkout, path: approve.approved(
        checkout, world.SLUG, approve.Asked(by="owner", path=path)
    ),
    "skip": lambda checkout, _: skipping.skipped(checkout, world.SLUG, "yes"),
    "change": lambda checkout, path: change.changed(
        checkout, world.SLUG, path, "his note"
    ),
    "change --typed": lambda checkout, _: typed.typed(checkout, world.SLUG, "his note"),
    "change --unchanged": lambda checkout, _: typed.unchanged(checkout, world.SLUG),
    "read start": lambda checkout, _: persona.noted(
        checkout, world.SLUG, ("start", "lem"), None
    ),
    "record": lambda checkout, _: show.recorded(checkout, world.SLUG),
    "grill start": lambda checkout, _: grill_start.started(checkout, world.SLUG),
    "grill done": lambda checkout, _: grill_done.ended(
        checkout, world.SLUG, 1, (None, "no tokens", False)
    ),
}

READS: dict[str, Call] = {
    "show": lambda checkout, _: show.shown(checkout, world.SLUG),
    "approved": lambda checkout, _: marks.approved(checkout, world.SLUG),
    "digest": lambda checkout, path: marks.marked(checkout, world.SLUG, path),
    "grilled": lambda checkout, _: grilled.grilled(checkout, world.SLUG),
    "grill wait": lambda checkout, _: grill_wait.waited(
        checkout, world.SLUG, lambda _: None
    ),
    "change --pairs": lambda checkout, _: change.again(checkout, world.SLUG),
}


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """A workspace with one task in its interview, begun on `OLD`, and its criteria."""
    folder = world.workspace(tmp_path / "shop")
    made = record(world.SLUG, status="shaping", shape=SHAPE, hold=world.INTERVIEW)
    tasks.create(folder / places.STATE, replace(made, release=OLD))
    world.sheet(folder, world.FULL + world.LOAD)
    return folder


def sheet_of(checkout: Path) -> Path:
    return places.task_folder(checkout / places.STATE, world.SLUG) / "criteria.md"


@pytest.mark.parametrize("call", WRITES.values(), ids=WRITES.keys())
def test_a_write_stops_a_task_two_releases_back_with_the_hold_release(
    checkout: Path, call: Call
) -> None:
    with pytest.raises(Refusal) as refused:
        call(checkout, sheet_of(checkout))
    assert refused.value.code == "release"
    assert "/lem drop gift-note, then /lem resume gift-note" in refused.value.why
    found = world.read(checkout)
    assert isinstance(found.task.hold, ReleaseHold)
    assert found.task.criteria.approvals == ()
    assert found.task.criteria.skip is None


def test_the_red_check_stops_a_task_two_releases_back_too(checkout: Path) -> None:
    ran = lem("criteria", "red", world.SLUG, cwd=checkout)
    assert ran.code == 1
    refusal = ran.envelope()["refusal"]
    assert isinstance(refusal, dict)
    assert refusal["code"] == "release"
    assert isinstance(world.read(checkout).task.hold, ReleaseHold)


@pytest.mark.parametrize("call", READS.values(), ids=READS.keys())
def test_a_read_shows_a_task_two_releases_back_and_writes_nothing(
    checkout: Path, call: Call
) -> None:
    before = world.read(checkout)
    try:
        call(checkout, sheet_of(checkout))
    except Refusal as refused:
        assert refused.code != "release"
    after = world.read(checkout)
    assert after.revision == before.revision
    assert after.task.hold == world.INTERVIEW
