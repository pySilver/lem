"""The evidence a merge reads again under the merge lock, against the owner's own word
(`model/landing/merge.py`, `decide`; `merge_evidence.py`; `destination.py`, `same_pull`;
`checks.py`, `holds`): his word for the proposed tip merges nothing on red checks, on checks of
another tip, into a base that is now protected, or through a pull request of another number at
the same URL or at another head; with each piece of evidence as on record, his word merges. The
merge agent merges nothing into a protected base either.

The kept property tests of `tests/model/test_merge.py` hold the rest of these rows: a merge goes
only through the open request at the proposed tip Lem pushed, at its URL and into the task's
base, and onto a base the checks or a safe read covered. Their draws never change the number,
and with the forge's check of the head, or the guard of a protected base, left out, they passed
in one run each (2026-12-09), so the number, the head and the protected base are cases here."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.landing import merge, merge_call
from lem.model.landing.world import Rules
from unit.landing.merges import BY_MERGER, BY_OWNER, facing, opened
from unit.landing.worlds import CHECKED, OTHER, SEEN, TIP, TREE

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

COVERS = f"no passed run of the checks covers {TIP} with the checks as they are now: "
PROTECTED = Rules(base="main", commands=("true",), protected=("main",))
PROTECTED_WHY = "main is in branch.protected of .lem/settings.toml: Lem merges nothing"

# Each piece of evidence that does not hold: the record and the world that give it, and the
# code and the words of the refusal.
ROWS: dict[str, tuple[Record, World, str, str]] = {
    "red checks": (
        opened(checked=replace(CHECKED, outcome="red")),
        facing(),
        "checks-changed",
        f"{COVERS}the checks of this tip are red",
    ),
    "checks of another tip": (
        opened(checked=replace(CHECKED, tip=OTHER)),
        facing(),
        "checks-changed",
        f"{COVERS}no run of the checks covers this tip on its base",
    ),
    "a protected base": (
        opened(),
        facing(rules=PROTECTED),
        "protected",
        PROTECTED_WHY,
    ),
    "another number at the same URL": (
        opened(),
        facing(pull=replace(SEEN, number=2)),
        "no-pull",
        f"the forge shows {SEEN.url}, not the pull request on record",
    ),
    "another head": (
        opened(),
        facing(pull=replace(SEEN, head=OTHER)),
        "tip",
        f"the pull request's head is {OTHER}, not the proposed {TIP}",
    ),
}


@pytest.mark.parametrize("row", ROWS)
def test_merge_evidence_his_word_is_refused_on_evidence_that_does_not_hold(
    row: str,
) -> None:
    record, world, code, why = ROWS[row]
    found = merge.decide(record, world, BY_OWNER, TREE)
    assert isinstance(found, Refusal), found
    assert (found.code, found.why) == (code, why)


def test_merge_evidence_the_merge_agent_merges_nothing_into_a_protected_base() -> None:
    found = merge.decide(opened(), facing(rules=PROTECTED), BY_MERGER, TREE)
    assert isinstance(found, Refusal), found
    assert (found.code, found.why) == ("protected", PROTECTED_WHY)


def test_merge_evidence_his_word_merges_when_the_evidence_holds() -> None:
    """The control: the same record and world as each row, but for the one piece of evidence
    the row changes, let his word merge the proposed tip."""
    found = merge.decide(opened(), facing(), BY_OWNER, TREE)
    assert isinstance(found, merge_call.Merging), found
    assert (found.intent.tip, found.intent.by) == (TIP, "owner")
