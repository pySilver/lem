"""Who merges a careful change (`model/landing/merge.py`, `propose.made`,
`model/owner/merging.py`): the merge agent, on its read's `merge`, where `branch.careful` says
`agent`; the owner where it says `owner` or says nothing, where `branch.land` says `owner`, and
on his own careful word whatever the settings say."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.model.landing import merge, merge_call, propose
from lem.model.landing.merge_careful import Careful, Known
from lem.model.landing.world import Rules
from lem.model.owner import merging, waiting
from lem.model.owner.looks import Look, MergeBasis
from lem.records.landing.review import Counts
from lem.records.task import Shape
from unit.landing.merges import BY_MERGER, alone, code_of, facing, opened
from unit.landing.proposals import full, with_landing
from unit.landing.worlds import MOMENT, OPENED, READ, REVIEWED, TREE, world
from unit.owner import looked

if TYPE_CHECKING:
    from lem.records.landing.merge import Merger
    from lem.records.record import Record

AGENT = Rules(base="main", careful="agent", commands=("true",))
OWNER = Rules(base="main", commands=("true",))
LAND_OWNER = Rules(base="main", land="owner", careful="agent", commands=("true",))
CAREFUL_PROPOSAL = replace(OPENED["proposed"], careful=True)
MONEY = Shape(type="feat", why="w", track="full", careful=("money",))


def careful_open(**landing: object) -> Record:
    """An open task with a careful proposal whose read says merge."""
    return opened(**{"proposed": CAREFUL_PROPOSAL, **landing})


def test_the_merge_agent_merges_a_careful_change_it_finds_right_where_the_settings_say_agent() -> (
    None
):
    record = careful_open()
    world = facing(rules=AGENT)
    assert merge.authority(record, world) is None
    assert merge.due(record, world).by == "merger"
    assert isinstance(merge.decide(record, world, BY_MERGER, TREE), merge_call.Merging)


@pytest.mark.parametrize(
    ("record", "rules", "why"),
    [
        (careful_open(), OWNER, merge.CAREFUL),
        (careful_open(), LAND_OWNER, merge.LAND_OWNER),
        (careful_open(reads=(replace(READ, verdict="call"),)), AGENT, merge.CALLS),
        (careful_open(reads=()), AGENT, merge.CALLS),
    ],
    ids=["no careful line", "the owner lands", "the read calls him", "no read"],
)
def test_the_owner_merges_a_careful_change_the_settings_or_the_read_give_him(
    record: Record, rules: Rules, why: str
) -> None:
    world = facing(rules=rules)
    assert merge.authority(record, world) == why
    assert merge.due(record, world).by == "owner"
    assert code_of(merge.decide(record, world, BY_MERGER, TREE)) == "merger-rule"


def test_the_why_of_a_careful_change_the_owner_merges_says_so_in_his_words() -> None:
    assert merge.authority(careful_open(), facing()) == (
        "the request is careful: the owner merges it"
    )


def test_the_owners_own_careful_word_makes_him_merge_whatever_the_settings_say() -> (
    None
):
    record = careful_open()
    said = replace(record, task=replace(record.task, owner_careful=MOMENT))
    assert merge.authority(said, facing(rules=AGENT)) == merge.CAREFUL
    agent = Known(land="agent", careful="agent")
    assert merge.authority(said, verdict=False, known=agent) == merge.CAREFUL


def test_a_careful_request_that_is_not_green_calls_the_owner_where_the_settings_say_agent() -> (
    None
):
    record = alone()
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    careful = replace(
        record,
        landing=replace(landing, proposed=replace(landing.proposed, careful=True)),
    )
    assert merge.authority(careful, facing(rules=AGENT)) == merge.NOT_GREEN


@pytest.mark.parametrize(
    ("rules", "owner_careful", "acts"),
    [
        (AGENT, False, "merger"),
        (OWNER, False, "owner"),
        (AGENT, True, "owner"),
        (LAND_OWNER, False, "owner"),
    ],
    ids=["agent", "no careful line", "his careful word", "the owner lands"],
)
def test_the_proposal_names_who_merges_a_careful_change_as_the_merge_rule_does(
    rules: Rules, *, owner_careful: bool, acts: str
) -> None:
    reviewed = replace(REVIEWED, kind="full", counts=Counts())
    record = with_landing(full(shape=MONEY), reviews=(reviewed,))
    if owner_careful:
        record = replace(record, task=replace(record.task, owner_careful=MOMENT))
    made = propose.made(record, world(rules=rules), ("money",))
    assert (made.green, made.careful, made.who_acts) == (True, True, acts)


@pytest.mark.parametrize(
    ("careful", "who", "why"),
    [
        ("agent", "owner", None),
        ("owner", "owner", merge.CAREFUL),
        (None, "merger", None),
        (None, "owner", merge.CAREFUL),
    ],
    ids=["agent", "owner", "the proposal says merger", "the proposal says owner"],
)
def test_the_owner_list_reads_who_merges_a_careful_change_from_the_settings_it_has(
    careful: Careful | None, who: Merger, why: str | None
) -> None:
    proposal = replace(looked.proposed(who=who), careful=True)
    found = looked.opened(proposed=proposal, reads=(looked.read("merge"),))
    land = "agent" if careful else None
    basis = MergeBasis(tree=looked.TREE, base=looked.BASE, land=land, careful=careful)
    seen = Look(record=found.record, basis=basis)
    assert merging.owner_reason(seen) == why
    assert merging.merge_wait(seen) == ("merges" if why is None else "owner")


def test_waits_for_you_shows_no_merge_review_for_a_careful_change_the_agent_merges() -> (
    None
):
    proposal = replace(looked.proposed(who="owner"), careful=True)
    found = looked.opened(proposed=proposal, reads=(looked.read("merge"),))
    basis = MergeBasis(tree=looked.TREE, base=looked.BASE, land="agent")
    agent = Look(record=found.record, basis=replace(basis, careful="agent"))
    owner = Look(record=found.record, basis=replace(basis, careful="owner"))
    assert waiting.rows((agent,), away=False, now=looked.LATER) == ()
    rows = waiting.rows((owner,), away=False, now=looked.LATER)
    assert [(row.kind, row.why) for row in rows] == [
        ("review", merge.CAREFUL),
        ("merge", None),
    ]
