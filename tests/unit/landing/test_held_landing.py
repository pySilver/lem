"""A landing does not go on past a hold that only the owner clears
(`docs/plans/2026-12-11-owner-refusals-hold-the-task.md`, criterion 7): `lem land next` names the
wait, never `propose` or `merge`, and `lem land start` refuses with the hold's line.

Each hold is written in its form, a `Blocked` with the old keys only, told by the first words of
its `why` (the owner's O17a), as the record holds it and as Lem 0.4.29 reads it."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.landing import phases, start
from lem.records.holds import Blocked
from unit.landing.merges import facing, opened
from unit.landing.worlds import MOMENT, PREPARED, task, world

if TYPE_CHECKING:
    from lem.records.record import Record

RELEASE = Blocked(
    why=(
        "waits for a release of Lem after 0.4.29: the body has 71,732 characters, and "
        "GitHub takes 65,536"
    ),
    fix="a release of Lem after 0.4.29, on the owner's word, lifts the hold",
    since=MOMENT,
)
STEP = Blocked(
    why="waits for the owner's step: the reviews could not move into their archive",
    fix="put the reviews folder right, then say go on",
    since=MOMENT,
)


def held(record: Record, hold: Blocked) -> Record:
    """The record with `hold` on its task."""
    return replace(record, task=replace(record.task, hold=hold))


@pytest.mark.parametrize("hold", [RELEASE, STEP], ids=["release", "step"])
def test_the_landing_waits_on_the_hold_and_its_start_refuses_with_its_line(
    hold: Blocked,
) -> None:
    # a landing whose proposal is due, and an open pull request whose read says merge
    preparing = phases.due(held(task("landing", **PREPARED), hold), world())
    merging = phases.due(held(opened(), hold), facing())
    assert (preparing.step, merging.step) == ("wait", "wait")
    assert hold.why in preparing.why
    assert hold.why in merging.why
    refused = start.decide(
        held(task("ready"), hold), world(), start.Facts(), conflicting=False
    )
    assert isinstance(refused, Refusal)
    assert refused.code == "held"
    assert hold.why in refused.why
