"""Green: the cases the green table (`green/test_green.py`) does not hold: the words of a reason
in today's pull request (`main:tests/unit/test_land_text.py`), the experts by `branch.one_lab`
through the proposal, the owner's approval of a proposal of Lem 0.4.8, and the careful call that
makes a fast task a person's to read."""

from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.board.views import reasons
from lem.model.landing import (
    green,
    merge_approval,
    merge_approval_keys,
    propose,
    propose_careful,
)
from lem.model.landing.propose_facts import Facts, Settings
from lem.records.decisions import Answered
from lem.records.landing.propose import Proposed, Standing
from lem.records.task import Shape
from lem.records.work import Plan
from unit.landing.proposals import (
    FACTS,
    approval,
    changed,
    full,
    picked,
    small,
    taken,
    with_landing,
)
from unit.landing.worlds import MOMENT, REVIEWED, RULES, world

if TYPE_CHECKING:
    from lem.model.decisions.experts import OneLab


CLAUDE = Answered(family="claude", pick="b")
CODEX = Answered(family="codex", pick="b")
# Each row: the decision, and whether it keeps the request green where `branch.one_lab` says
# "agent" and where it says "owner".
ROWS = {
    "two families agree": (
        taken(1, "Where", "b", "experts", answered=(CLAUDE, CODEX)),
        True,
        True,
    ),
    "two seats of one family agree": (
        taken(1, "Where", "b", "experts", answered=(CLAUDE, CLAUDE)),
        True,
        False,
    ),
    "one expert alone": (
        taken(1, "Where", "b", "experts", answered=(CLAUDE,), advisers=("fable",)),
        True,
        False,
    ),
    "a split": (
        taken(
            1,
            "Where",
            "b",
            "experts",
            answered=(CLAUDE, Answered(family="claude", pick="a")),
        ),
        False,
        False,
    ),
    # a seat that another agent answered: its family is unknown and never counts, so the
    # known one carries the decision alone
    "one known and one unknown family": (
        taken(
            1,
            "Where",
            "b",
            "experts",
            answered=(CLAUDE, Answered(family="unknown", pick="b")),
        ),
        True,
        False,
    ),
    "two unknown families": (
        taken(
            1,
            "Where",
            "b",
            "experts",
            answered=(Answered(family="unknown", pick="b"),) * 2,
        ),
        False,
        False,
    ),
    "a record of the release before with no answers": (
        taken(1, "Where", "b", "experts", advisers=("fable", "astra")),
        False,
        False,
    ),
    "the dialectic": (
        taken(1, "Where", "b", "dialectic", answered=(CLAUDE, CODEX)),
        False,
        False,
    ),
    "a pick no level settled": (
        taken(1, "Where", "b", "lead", unsettled=True),
        False,
        False,
    ),
}


@pytest.mark.parametrize("one_lab", ["agent", "owner"])
@pytest.mark.parametrize("row", ROWS)
def test_each_decision_keeps_it_green_by_the_one_lab_setting_or_not(
    row: str, one_lab: OneLab
) -> None:
    decision, by_agent, by_owner = ROWS[row]
    rules = replace(RULES, one_lab=one_lab)
    made = propose.made(full(decisions=(decision,)), world(rules=rules), ())
    assert made.one_lab == one_lab
    found = made.reasons
    keeps = by_agent if one_lab == "agent" else by_owner
    assert found == () if keeps else len(found) == 1
    if decision.by == "experts" and not keeps:
        assert found[0].endswith("which no two model families settled")


OWNER = world(rules=replace(RULES, one_lab="owner"))


# Each row: the experts named for the decision, its reason as Lem 0.4.8 wrote it into the
# proposal, and the digest of that reason and the criteria's mark that his standing merge
# holds (`merge_texts.digest_of` of 0.4.8: the sha256 of the JSON of both).
@pytest.mark.parametrize(
    ("advisers", "line", "digest"),
    [
        pytest.param(
            ("fable", "astra"),
            (
                'decision 1 was taken without the owner (Where): "b", by the experts, which '
                "no two model families settled"
            ),
            "0b3081ad6bcee66a9e03da10a65c6be387904e505b5a66c05f97f817a1076001",
            id="one answer, two seats named",
        ),
        pytest.param(
            ("fable",),
            (
                'decision 1 was taken without the owner (Where): "b", by one expert, which no '
                "two model families settled"
            ),
            "1937b4547a93a78a442a5d7955162abc892388d51306faec34212f63778f2905",
            id="one answer, one seat named",
        ),
    ],
)
def test_his_approval_of_a_0_4_8_proposal_stands_while_the_board_counts_the_answers(
    advisers: tuple[str, ...], line: str, digest: str
) -> None:
    alone = taken(1, "Where", "b", "experts", answered=(CLAUDE,), advisers=advisers)
    # a proposal as Lem 0.4.8 writes it: no one_lab and no reason_keys
    written = msgspec.json.encode(
        {
            "tip": "a" * 40,
            "base": "b" * 40,
            "contract": "b441b9b17e84",
            "green": False,
            "reasons": [line],
            "who_acts": "owner",
            "at": "2026-11-25T10:00:00Z",
        }
    )
    old = msgspec.json.decode(written, type=Proposed)
    approved = Standing(tip=old.tip, reasons_digest=digest, by_act="board", at=MOMENT)
    kept = with_landing(full(decisions=(alone,)), proposed=old, standing=approved)
    asked = replace(alone, what="Which")
    other = replace(kept, task=replace(kept.task, decisions=(asked,)))
    for now in (None, world(), OWNER):
        assert merge_approval.stands(kept, now).standing == approved
        assert merge_approval.stands(other, now).why == merge_approval_keys.WORDS
    # the approval goes to a new proposal of the same change, and takes its tip
    assert kept.landing is not None
    made = propose.made(kept, OWNER, ())
    carried = merge_approval.moved(kept.landing, made, carried=True)
    assert carried == replace(approved, tip="1" * 40)
    shown = reasons.reasons(kept, "reasons", None, "/mac/lem")
    assert shown is not None
    [row] = shown.rows
    assert "by one expert" in row.detail[0]


def test_one_removed_after_a_pick_and_one_added_by_the_lead() -> None:
    pick = picked(1, "The one-line rule", "no such rule")
    removed = changed(
        2, "removed", 2, "A second line holds the date now.", was="x", decision=1
    )
    added = changed(
        3, "added", 2, "The importer reads whole lines only.", now="y", by="lead"
    )
    found = green.reasons(full(decisions=(pick, removed, added)), ())
    assert found[0] == (
        "criterion 2 was removed during the build: A second line holds the date now, "
        'after decision 1 (The one-line rule), where the dialectic took "no such rule"'
    )
    assert found[1].startswith("criterion 2 was added during the build: The importer")
    assert found[2].startswith("decision 1 was taken without the owner")


def test_criteria_approved_without_him_say_how() -> None:
    record = full()
    alone = replace(record.task.criteria, approvals=(approval("alone"),))
    away = replace(record, task=replace(record.task, criteria=alone, mode="alone"))
    assert green.reasons(away, ()) == (
        (
            "the owner did not approve the criteria: they were approved on 2026-11-25 while "
            "the task ran without the owner"
        ),
    )
    # A request somebody else wrote, with no word of his on the task now: the approval was
    # made while it ran without him, whatever its mode now.
    shape = Shape(type="feat", why="a word", track="full", someone_else=True)
    other = replace(record, task=replace(record.task, criteria=alone, shape=shape))
    assert green.reasons(other, ())[0].endswith("while the task ran without the owner")
    both = replace(other, task=replace(other.task, mode="alone"))
    assert green.reasons(both, ())[0].endswith("while the task ran without the owner")
    none = replace(record.task.criteria, approvals=())
    bare = replace(record, task=replace(record.task, criteria=none))
    assert green.reasons(bare, ()) == ("nobody approved the criteria",)


def test_a_careful_task_on_the_fast_track_is_not_green_and_on_the_standard_track_is() -> (
    None
):
    shape = Shape(type="docs", why="a word", track="small", careful=("money",))
    record = small(shape=shape)
    careful = propose_careful.why(record, FACTS)
    assert careful == ("money",)
    assert green.reasons(record, careful) == (
        (
            "careful on the fast track (money): it took the fast track, with no interview, no "
            "personas' read of its criterion and no plan, so a person reads it"
        ),
    )
    assert green.reasons(full(), ("money",)) == ()


def test_the_careful_call_names_the_shape_the_plan_the_settings_and_the_review() -> (
    None
):
    plan = Plan(path="docs/plans/p.md", careful="a charge")
    called = replace(REVIEWED, careful=True, careful_why="it charges a card.")
    record = with_landing(full(plan=plan), reviews=(called,))
    team = Settings(
        before='[branch]\nbase = "main"\n', after='[branch]\nbase = "dev"\n'
    )
    facts = Facts(changed=(".lem/settings.toml",), settings=team)
    assert propose_careful.why(record, facts) == (
        "the plan says so",
        (
            "the change edits [branch] of .lem/settings.toml, Lem's own settings, which say "
            "for every later task what is careful, what the checks run, who merges and where "
            "a task lands"
        ),
        "the review says so: it charges a card",
    )
    gone = Facts(changed=(".lem/settings.toml",), settings=Settings(before="x = 1\n"))
    assert propose_careful.why(full(), gone)[0].startswith(
        "the change removes .lem/settings.toml"
    )
    local = Facts(
        changed=(".lem/settings.local.toml",), settings=Settings(local=(False, True))
    )
    assert propose_careful.why(full(), local)[0].startswith(
        "the change adds .lem/settings.local.toml, one machine's own settings"
    )
    broken = Facts(changed=(".lem/settings.toml",), settings=Settings(after="[x\n"))
    assert "does not read as TOML" in propose_careful.why(full(), broken)[0]
