"""A task begun two releases back stops at each `lem decisions` command that writes its record
(`log`, `criterion`, `breaker`), with the hold `release` and the message of the way on, as every
other command that acts on a named task does (`app/tasks/release.py`); a command that only shows
(`list`, `changes`, `pending`) reads it with no stop, as `lem task show` does."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.command import lem
from fakes.records import record
from lem.records.holds import ReleaseHold
from lem.records.task import Shape
from lem.store import places, tasks
from unit.criteria import world

if TYPE_CHECKING:
    from pathlib import Path

# A release older than the release before any Lem that runs this case.
OLD = "0.1.0"
SHAPE = Shape(type="feat", why="a column", track="full", then="interview")
WRITES = {
    "log": (
        "log",
        world.SLUG,
        "--by",
        "lead",
        "--what",
        "the empty cell",
        "--chose",
        "a dash",
        "--why",
        "the mean stays true",
    ),
    "criterion": (
        "criterion",
        world.SLUG,
        "--changed",
        "1",
        "--was",
        "the old words",
        "--now",
        "the new words",
        "--why",
        "the export changed",
        "--by",
        "lead",
    ),
    "breaker": ("breaker", world.SLUG, "--cause", "criteria"),
    "log --experts": (
        "log",
        world.SLUG,
        "--by",
        "experts",
        "--experts",
        "no-such-question",
        "--chose",
        "a dash",
        "--why",
        "the experts chose it",
    ),
}
READS = {
    "list": ("list", world.SLUG),
    "changes": ("changes", world.SLUG),
    "pending": ("pending",),
}


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """A workspace with one task that builds, begun on `OLD`, its breaker's document and its
    hand-over."""
    folder = world.workspace(tmp_path / "shop")
    made = record(world.SLUG, status="building", shape=SHAPE)
    tasks.create(folder / places.STATE, replace(made, release=OLD))
    task = places.task_folder(folder / places.STATE, world.SLUG)
    (task / "breaker.md").write_text("# The export needs a column\n", encoding="utf-8")
    (task / "handoff.md").write_text("# Handoff\n", encoding="utf-8")
    return folder


@pytest.mark.parametrize("words", WRITES.values(), ids=WRITES.keys())
def test_a_write_stops_a_task_two_releases_back_with_the_hold_release(
    checkout: Path, words: tuple[str, ...]
) -> None:
    ran = lem("decisions", *words, cwd=checkout)
    assert ran.code == 1
    refusal = ran.envelope()["refusal"]
    assert isinstance(refusal, dict)
    assert refusal["code"] == "release"
    assert "/lem drop gift-note, then /lem resume gift-note" in str(refusal["why"])
    found = world.read(checkout)
    assert isinstance(found.task.hold, ReleaseHold)
    assert found.task.decisions == ()


@pytest.mark.parametrize("words", READS.values(), ids=READS.keys())
def test_a_read_shows_a_task_two_releases_back_and_writes_nothing(
    checkout: Path, words: tuple[str, ...]
) -> None:
    before = world.read(checkout)
    ran = lem("decisions", *words, cwd=checkout)
    assert ran.code == 0
    after = world.read(checkout)
    assert after.revision == before.revision
    assert after.task.hold is None
