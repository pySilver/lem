"""The start of a round over drawn tasks and worlds (`model/landing/start.py`; `landing.md` B):
an ended task starts no round."""

from typing import TYPE_CHECKING

from hypothesis import given
from hypothesis import strategies as st

from lem.kernel.errors import Refusal
from lem.model.landing import start
from model.landings import LANDING, any_worlds, records

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record


@LANDING
@given(
    record=records(("landed", "dropped", "answered")),
    world=any_worlds(),
    conflicting=st.booleans(),
)
def test_an_ended_task_starts_no_round(
    record: Record, world: World, *, conflicting: bool
) -> None:
    found = start.decide(record, world, start.Facts(), conflicting=conflicting)
    assert isinstance(found, Refusal)
    assert found.code == "status"
