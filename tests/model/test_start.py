"""The start of a round and the base under it, over drawn tasks and worlds
(`model/landing/start.py`, `base.py`, `base_said.py`; `landing.md` B, E "Teammate commit"): an
ended task starts no round, and the refusal of a teammate's commit gives a fix that the reach
hook lets through."""

from typing import TYPE_CHECKING

from hypothesis import given
from hypothesis import strategies as st

from lem.kernel.errors import Refusal
from lem.model.landing import base, start
from lem.records.landing.record import Landing
from model.landings import LANDING, any_records, any_worlds, records

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

WHERE = "/work/fix-the-login"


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


@LANDING
@given(record=any_records(), world=any_worlds(), ahead=st.integers(0, 2))
def test_the_teammate_refusal_s_fix_takes_their_commits_by_a_line_the_reach_hook_lets_through(
    record: Record, world: World, ahead: int
) -> None:
    landing = record.landing or Landing()
    if world.rebasing or not base.foreign(landing, world):
        return
    commits = ("1234567 a teammate's fix",)
    found = base.decide(record, world, base.Facts(ahead=ahead, theirs=commits), WHERE)
    assert isinstance(found, Refusal)
    assert found.code == "teammate"
    # The fix brings their commits in by a merge on a feature, else by a rebase that the
    # reach hook takes under git's rebase.updateRefs (decision 42).
    took = (
        "pull --no-rebase" if world.feature is not None else "rebase --no-update-refs"
    )
    assert took in found.fix
