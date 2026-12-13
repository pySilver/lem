"""The owner's approval of a merge on a moved base, and what it stands through
(`model/landing/merge_recheck.py`, `refusal`; `merge_front.py`, `waits`; `merge.py`, `kept`;
`merge_approval.py` and `merge_approval_keys.py`, `stands`).

A red recheck on a moved base takes an approved task out of the merge line. A merge that is his
own, by one of his reasons, with no approval of his on record, stays his when origin's base moves
to a tree no read covers: no fresh read of the merge agent runs for it (the owner's ruling of
2026-12-03). His approval ends on GitHub's refusal of the tip.

The kept tests hold the rest of the rows: the refusal with `base` until the checks ran on the
moved base and Lem's own refusal for a moved base (`histories/test_owner_merge.py`), the subset
of his approved reasons (`unit/landing/test_stop_list.py`), a new must-fix key
(`model/test_approval.py`), a clean carry
(`unit/landing/test_carry.py::test_the_owners_merge_stands_while_the_change_and_its_reasons_stay`)
and a changed criterion (`::test_an_approved_change_of_the_criteria_ends_his_approval_and_carries_no_read`,
`model/test_approval.py::test_other_criteria_hold_it_with_the_same_reasons`)."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.model.landing import (
    merge,
    merge_approval,
    merge_front,
    propose,
)
from lem.records.landing.merge import Refused
from unit.landing.merges import (
    MOVED,
    facing,
    moved,
    opened,
)
from unit.landing.moved_owner import LAND_OWNER, stays_his
from unit.landing.worlds import BASED, CHECKED, MOMENT, TIP

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

LATER = MOMENT + timedelta(minutes=5)
# The tip of a builder's fix after a red recheck.
FIX = "7" * 40
GITHUB = Refused(
    tip=TIP,
    source="github",
    kind="rule",
    line="a required check failed",
    by="merger",
    at=MOMENT,
)


def approved(record: Record, world: World) -> Record:
    """`record` with a proposal made with the look `world`, and his approval of it, with the
    keys of its reasons."""
    landing = record.landing
    assert landing is not None
    made = propose.made(record, world, ())
    granted = merge_approval.granted(made, ("board", None), MOMENT, review_seen=None)
    return replace(
        record, landing=replace(landing, proposed=made, standing=granted, refused=None)
    )


def landed(record: Record, **landing: object) -> Record:
    """`record` with the landing's `landing` over it."""
    kept = record.landing
    assert kept is not None
    return replace(record, landing=replace(kept, **landing))


GREEN = approved(opened(), facing())
# His approval of the request with its checks red: the reason he approved is that they did not
# pass, so a red recheck adds no reason, and only the red run takes it out of the line.
ON_RED = approved(opened(checked=replace(CHECKED, outcome="red")), facing())


def recheck(green: Record = GREEN, **landing: object) -> Record:
    """The approved task `green` in its recheck on `MOVED`: landing, preparing, its branch
    rebased there and its checks passed there, with the landing's `landing` over it."""
    fields = {
        "phase": "preparing",
        "based": replace(BASED, base=MOVED),
        "checked": replace(CHECKED, base=MOVED),
        **landing,
    }
    record = landed(green, **fields)
    return replace(record, task=replace(record.task, status="landing"))


# Each point of the recheck, and whether the approval waits in the merge line there.
LINE: dict[str, tuple[Record, bool]] = {
    "a red recheck of his approval of red checks": (
        recheck(
            green=ON_RED,
            checked=replace(CHECKED, base=MOVED, outcome="red"),
        ),
        False,
    ),
    "the red recheck's refusal, its fix passed": (
        recheck(
            checked=replace(CHECKED, tip=FIX, base=MOVED),
            refused=Refused(
                tip=FIX, source="lem", kind="rule", by="owner", line="red", at=LATER
            ),
        ),
        False,
    ),
}


@pytest.mark.parametrize("row", LINE)
def test_approval_a_red_recheck_leaves_the_merge_line(row: str) -> None:
    record, waits = LINE[row]
    assert merge_front.waits(record) is waits
    assert (merge_front.front((record,), land="agent") == record.task.slug) is waits


# Each reason of his that makes the merge his own: the record, and the world before the move.
HIS: dict[str, tuple[Record, World]] = {
    "his review word": (
        replace(opened(), task=replace(opened().task, owner_review=MOMENT)),
        facing(),
    ),
    "land owner": (opened(), facing(rules=LAND_OWNER)),
}


@pytest.mark.parametrize("row", HIS)
def test_approval_his_own_merge_on_a_moved_base_asks_no_read_of_the_merge_agent(
    row: str,
) -> None:
    """An open task that waits for his first word: one of his reasons holds, no approval of
    his is on record, and origin's base moved to a tree no read covers. `lem land next` names
    his merge there as before the move, and no `merge-review`."""
    record, before = HIS[row]
    landing = record.landing
    assert landing is not None
    assert landing.standing is None
    assert merge.authority(record, before, verdict=False) is not None
    stays_his(record, before, moved(rules=before.rules))


# Each change after his approval, and the one value the why it does not stand then carries:
# the new key's subject, or GitHub's line; None: it stands.
STANDS: dict[str, tuple[Record, str | None]] = {
    "GitHub's refusal of the tip": (landed(GREEN, refused=GITHUB), GITHUB.line),
}


@pytest.mark.parametrize("row", STANDS)
def test_approval_what_his_approval_stands_through_and_what_ends_it(row: str) -> None:
    record, carries = STANDS[row]
    answer = merge_approval.stands(record, facing())
    assert (answer.why is None) is (carries is None), answer.why
    assert carries is None or carries in (answer.why or "")
    assert (answer.standing is None) is (carries is not None)
