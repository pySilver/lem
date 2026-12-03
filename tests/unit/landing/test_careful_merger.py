"""Who merges a careful change (`model/landing/merge.py`, `propose.made`,
`model/owner/merging.py`): a careful topic alone does not make the merge the owner's. The merge
agent merges a green careful change on its read's `merge`, with no setting and whatever his
careful word; the owner merges it for each other input of the rule: `branch.land = "owner"` in
the project's file or in his own, his word that he reviews it, a request that is not green, a
feature, a read that calls him or no read, and no careful call. A proposal that Lem 0.4.16 made
for a careful task, with its saved `who_acts = "owner"`, is decided by the rule as it is now."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.model.landing import feature, merge, merge_call, merge_careful, propose
from lem.model.landing.feature_seen import Feature
from lem.model.landing.merge_careful import Known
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
    from lem.model.landing.world import World
    from lem.records.record import Record

AGENT = Rules(base="main", commands=("true",))
LAND_OWNER = Rules(base="main", land="owner", commands=("true",))
OWN_LAND = Rules(base="main", land="owner", own_land=True, commands=("true",))
CAREFUL_PROPOSAL = replace(OPENED["proposed"], careful=True)
MONEY = Shape(type="feat", why="w", track="full", careful=("money",))


def careful_open(**landing: object) -> Record:
    """An open task with a careful proposal whose read says merge."""
    return opened(**{"proposed": CAREFUL_PROPOSAL, **landing})


def worded(record: Record, **task: object) -> Record:
    """The record with the owner's words `task` on its task (`owner_careful`, `owner_review`)."""
    return replace(record, task=replace(record.task, **task))


def standard(record: Record, **task: object) -> Record:
    """The record on the standard track, with the owner's words `task`: on the fast track his
    careful word makes it not green (`green.py`, `fast`)."""
    criteria = replace(record.task.criteria, size="full")
    return worded(record, criteria=criteria, **task)


def careful_alone() -> Record:
    """A careful request that is not green: it ran without the owner."""
    record = alone()
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    proposed = replace(landing.proposed, careful=True)
    return replace(record, landing=replace(landing, proposed=proposed))


def test_the_merge_agent_merges_a_green_careful_change_with_no_setting() -> None:
    record = careful_open()
    found = facing(rules=AGENT)
    assert merge_careful.careful(record)
    assert merge.authority(record, found) is None
    assert merge.due(record, found).by == "merger"
    assert isinstance(merge.decide(record, found, BY_MERGER, TREE), merge_call.Merging)


def test_his_careful_word_alone_gives_the_merge_to_nobody_but_the_merge_agent() -> None:
    full_set = (replace(REVIEWED, kind="full"),)
    said = standard(careful_open(reviews=full_set), owner_careful=MOMENT)
    assert merge.authority(said, facing(rules=AGENT)) is None
    assert merge.due(said, facing(rules=AGENT)).by == "merger"
    known = Known(land="agent")
    assert merge.authority(said, verdict=False, known=known) is None


RULE: dict[str, tuple[Record, World, str]] = {
    "the project's file says owner": (
        careful_open(),
        facing(rules=LAND_OWNER),
        merge.LAND_OWNER,
    ),
    "his own file says owner": (careful_open(), facing(rules=OWN_LAND), merge.LAND_OWN),
    "he reviews this one": (
        worded(careful_open(), owner_review=MOMENT),
        facing(),
        merge.REVIEWS,
    ),
    "not green": (careful_alone(), facing(), merge.NOT_GREEN),
    "a feature": (careful_open(), facing(feature=Feature()), feature.OWNER),
    "the read calls him": (
        careful_open(reads=(replace(READ, verdict="call"),)),
        facing(),
        merge.CALLS,
    ),
    "no read": (careful_open(reads=()), facing(), merge.CALLS),
    "no careful call": (
        careful_open(reviews=(replace(REVIEWED, careful=None, careful_why=None),)),
        facing(),
        merge.NO_CALL,
    ),
}


@pytest.mark.parametrize("case", RULE)
def test_each_other_input_of_the_rule_still_makes_a_careful_merge_the_owners(
    case: str,
) -> None:
    record, found, why = RULE[case]
    assert merge.authority(record, found) == why
    assert merge.due(record, found).by == "owner"
    assert code_of(merge.decide(record, found, BY_MERGER, TREE)) == "merger-rule"


@pytest.mark.parametrize(
    ("rules", "words", "acts"),
    [
        (AGENT, {}, "merger"),
        (AGENT, {"owner_careful": MOMENT}, "merger"),
        (AGENT, {"owner_review": MOMENT}, "owner"),
        (LAND_OWNER, {}, "owner"),
        (OWN_LAND, {}, "owner"),
    ],
    ids=[
        "careful alone",
        "his careful word",
        "he reviews this one",
        "the owner lands",
        "his own file",
    ],
)
def test_the_proposal_names_who_merges_a_careful_change_as_the_merge_rule_does(
    rules: Rules, words: dict[str, object], acts: str
) -> None:
    reviewed = replace(REVIEWED, kind="full", counts=Counts())
    record = worded(with_landing(full(shape=MONEY), reviews=(reviewed,)), **words)
    made = propose.made(record, world(rules=rules), ("money",))
    assert (made.green, made.careful, made.who_acts) == (True, True, acts)


def release_before() -> Record:
    """A task of Lem 0.4.16 that the owner called careful: its proposal saved his careful word
    and `who_acts = "owner"`, the merge that release gave him for it."""
    proposed = replace(looked.proposed(who="owner"), careful=True, owner_careful=True)
    found = looked.opened(proposed=proposed, reads=(looked.read("merge"),))
    return standard(found.record, owner_careful=MOMENT)


def test_a_careful_proposal_of_the_release_before_is_decided_by_the_rule_now() -> None:
    record = release_before()
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    assert landing.proposed.who_acts == "owner"
    basis = MergeBasis(tree=looked.TREE, base=looked.BASE, land="agent")
    seen = Look(record=record, basis=basis)
    assert merging.owner_reason(seen) is None
    assert merging.merge_wait(seen) == "merges"
    assert waiting.rows((seen,), now=looked.LATER) == ()


def test_the_owner_list_with_no_settings_still_reads_the_saved_actor() -> None:
    record = release_before()
    seen = Look(record=record, basis=MergeBasis(tree=looked.TREE, base=looked.BASE))
    assert merging.owner_reason(seen) == merge.LAND_OWNER
    assert merging.merge_wait(seen) == "owner"


def test_waits_for_you_shows_no_merge_review_for_a_careful_change_the_agent_merges() -> (
    None
):
    proposal = replace(looked.proposed(), careful=True)
    found = looked.opened(proposed=proposal, reads=(looked.read("merge"),))
    basis = MergeBasis(tree=looked.TREE, base=looked.BASE, land="agent")
    assert (
        waiting.rows((Look(record=found.record, basis=basis),), now=looked.LATER) == ()
    )
    owner = Look(record=found.record, basis=replace(basis, land="owner"))
    rows = waiting.rows((owner,), now=looked.LATER)
    assert [(row.kind, row.why) for row in rows] == [
        ("review", merge.LAND_OWNER),
        ("merge", None),
    ]
