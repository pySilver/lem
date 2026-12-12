"""The repair of a criterion's test that the base broke takes the landing's repair loop
(criterion 3 of `docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 2, and
question 11 of its talk): when `lem land polish --done` named a test the base broke, the pass is
not done and no run of the checks is on record, and the repair limit still takes the landing, so
that `lem land checks SLUG --repair-limit` blocks it after two builders could not repair it.

The landing is read from its JSON, with no name the change adds, so that on a release with no
list of named tests the record reads past it and `repair_limit.allowed` answers False there."""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.model.landing import repair_limit
from lem.records.landing.record import Landing
from lem.records.task import Shape

if TYPE_CHECKING:
    from lem.records.record import Record

# The pass's start, the base and the tip of the run that named the test.
REFERENCE = "8" * 40
BASE = "b" * 40
TIP = "c" * 40
NAMED: dict[str, object] = {
    "criterion": 1,
    "command": "sh tests/seats.sh",
    "files": ["tests/seats.sh"],
    "base": BASE,
    "reference": REFERENCE,
    "tip": TIP,
    "at": MOMENT,
}


def polishing(*named: dict[str, object]) -> Record:
    """A task of the standard track in its landing, whose polish pass started at `REFERENCE`
    and is not done, with `named` as the landing's list of the tests the base broke."""
    made = record(
        status="landing", shape=Shape(type="fix", why="a fixture", track="full")
    )
    found = {
        "polished": {"before": REFERENCE, "at": MOMENT},
        "base_broken": list(named),
    }
    return replace(made, landing=msgspec.convert(found, Landing))


def test_the_repair_limit_takes_a_pass_whose_done_named_a_test_the_base_broke() -> None:
    assert repair_limit.allowed(polishing(NAMED))
    assert not repair_limit.allowed(polishing())
