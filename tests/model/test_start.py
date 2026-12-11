"""The start of a round and the base under it, over drawn tasks and worlds
(`model/landing/start.py`, `begin.py`, `base.py`, `base_kept.py`, `base_said.py`; `landing.md`
B, E "Recovery", "Relands", "Teammate commit"): an ended task starts no round; an open task's
start is the next round, counted, and any other goes on with the round on record; the mark a
rebase leaves before it is undone whole; and a second rebase is refused only for the tip Lem's
own rebase made that nobody published."""

from typing import TYPE_CHECKING

from hypothesis import given
from hypothesis import strategies as st

from lem.kernel.errors import Refusal
from lem.model.landing import base, base_said, start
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
@given(any_records(), any_worlds())
def test_a_second_rebase_is_refused_only_for_the_tip_lem_s_own_unpublished_rebase_made(
    record: Record, world: World
) -> None:
    landing = record.landing or Landing()
    again = base_said.again(record, world, WHERE)
    if again is None:
        return
    based, proposed = landing.based, landing.proposed
    assert based is not None
    assert based.before != based.tip == world.tip
    assert based.tip not in {landing.pushed, proposed.tip if proposed else None}
    assert landing.resolution is None
    assert f"reset --hard {based.before}" in again.fix


@LANDING
@given(
    record=any_records(),
    world=any_worlds(),
    ahead=st.integers(0, 2),
    theirs=st.booleans(),
)
def test_base_refuses_a_teammate_s_commit_and_a_rebase_in_progress(
    record: Record, world: World, ahead: int, *, theirs: bool
) -> None:
    landing = record.landing or Landing()
    commits = ("1234567 a teammate's fix",) if theirs else ()
    found = base.decide(record, world, base.Facts(ahead=ahead, theirs=commits), WHERE)
    if world.rebasing:
        assert isinstance(found, Refusal)
        assert found.code == "rebase-in-progress"
    elif base.foreign(landing, world) and commits:
        assert isinstance(found, Refusal)
        assert found.code == "teammate"
        # The fix brings their commits in by a merge on a feature, else by a rebase that the
        # reach hook takes under git's rebase.updateRefs (decision 42).
        took = (
            "pull --no-rebase"
            if world.feature is not None
            else "rebase --no-update-refs"
        )
        assert took in found.fix
    elif found == "onto":
        assert world.base_in_tip
        assert ahead
