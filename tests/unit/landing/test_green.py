"""Green: the cases the green table (`green/test_green.py`) does not hold: the words of a reason
in today's pull request (`main:tests/unit/test_land_text.py`), the experts by `branch.one_lab`
through the proposal, a proposal of Lem 0.4.8, and the careful call that makes a fast task a
person's to read."""

from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.model.criteria import contract
from lem.model.landing import (
    careful,
    green,
    merge_approval,
    merge_texts,
    propose,
    propose_careful,
)
from lem.model.landing.propose_facts import Facts, Settings
from lem.records.approvals import Silent
from lem.records.decisions import Answered
from lem.records.landing.checks import CriterionCheck
from lem.records.landing.propose import Proposed, Standing
from lem.records.task import Shape
from lem.records.work import Plan
from unit.landing.proposals import (
    FACTS,
    QUIET,
    approval,
    breaker,
    changed,
    full,
    picked,
    small,
    taken,
    with_landing,
)
from unit.landing.worlds import CHECKED, MOMENT, REVIEWED, RULES, world

if TYPE_CHECKING:
    from lem.model.decisions.experts import OneLab


def test_one_expert_alone_is_named_as_one_and_two_as_the_experts() -> None:
    one = taken(1, "The word's case", "upper case", "experts", advisers=("fable",))
    [line] = green.reasons(full(decisions=(one,)), ())
    assert line.startswith("decision 1 was taken without the owner (The word's case)")
    assert line.endswith(", by one expert, which no two model families settled")
    two = taken(1, "Where", "b", "experts", advisers=("fable", "astra"))
    assert green.reasons(full(decisions=(two,)), ())[0].endswith(
        ", by the experts, which no two model families settled"
    )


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


ALONE = taken(1, "Where", "b", "experts", answered=(CLAUDE,), advisers=("fable",))
OWNER = world(rules=replace(RULES, one_lab="owner"))


def test_every_reader_takes_the_value_the_proposal_took_until_it_is_proposed_again() -> (
    None
):
    record = full(decisions=(ALONE,))
    made = propose.made(record, world(), ())
    assert (made.green, made.one_lab) == (True, "agent")
    # the new key goes beside the keys Lem 0.4.8 reads, which a struct of msgspec with no
    # forbid_unknown_fields reads past
    written = msgspec.json.decode(msgspec.json.encode(made))
    assert written.pop("one_lab") == "agent"
    assert {"tip", "base", "green", "who_acts", "at"} <= set(written)
    proposed = with_landing(record, proposed=made)
    # the setting changed to "owner" after the proposal: no reader, with a world or none,
    # finds a reason until the next proposal takes the new value
    for now in (None, world(), OWNER):
        assert merge_texts.reasons_now(proposed, now) == ()
    assert not propose.made(proposed, OWNER, ()).green


# Each case: the experts named for the decision, its reason as Lem 0.4.8 wrote it into the
# proposal, and the digest of that reason and the criteria's mark that his standing merge
# holds (`merge_texts.digest_of` of 0.4.8: the sha256 of the JSON of both).
OLD_CASES = {
    "one answer, two seats named": (
        ("fable", "astra"),
        (
            'decision 1 was taken without the owner (Where): "b", by the experts, which no '
            "two model families settled"
        ),
        "0b3081ad6bcee66a9e03da10a65c6be387904e505b5a66c05f97f817a1076001",
    ),
    "one answer, one seat named": (
        ("fable",),
        (
            'decision 1 was taken without the owner (Where): "b", by one expert, which no two '
            "model families settled"
        ),
        "1937b4547a93a78a442a5d7955162abc892388d51306faec34212f63778f2905",
    ),
}


@pytest.mark.parametrize("case", OLD_CASES)
def test_a_proposal_of_lem_0_4_8_stays_not_green_for_every_reader_and_its_digest_holds(
    case: str,
) -> None:
    advisers, line, digest = OLD_CASES[case]
    alone = taken(1, "Where", "b", "experts", answered=(CLAUDE,), advisers=advisers)
    record = full(decisions=(alone,))
    # a proposal as Lem 0.4.8 writes it: no one_lab key
    written = msgspec.json.encode(
        {
            "tip": "1" * 40,
            "base": "b" * 40,
            "contract": "b441b9b17e84",
            "green": False,
            "reasons": [line],
            "who_acts": "owner",
            "at": "2026-11-25T10:00:00Z",
        }
    )
    old = msgspec.json.decode(written, type=Proposed)
    assert old.one_lab is None
    stands = Standing(tip=old.tip, reasons_digest=digest, by_act="board", at=MOMENT)
    kept = with_landing(record, proposed=old, standing=stands)
    for now in (None, world(), OWNER):
        assert merge_texts.reasons_now(kept, now) == (line,)
        assert merge_texts.digest_of((line,), contract.mark(record.task)) == digest
        assert merge_approval.stands(kept, now).standing == stands


def test_his_help_on_a_breaker_is_no_cause_nor_a_criterion_it_changed() -> None:
    lines = (
        breaker(1, "irreversible", irreversible="person"),
        taken(
            2,
            "Email the merchants",
            "send nothing",
            "owner",
            breaker=1,
            words="no email",
        ),
        changed(
            3, "removed", 2, "A second line holds the date now.", was="x", decision=2
        ),
    )
    assert green.reasons(full(decisions=lines), ()) == ()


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


def test_a_criterion_whose_test_nobody_saw_fail_on_the_base_is_not_green() -> None:
    record = with_landing(full(), checked=CHECKED)
    assert green.reasons(record, ()) == (
        "criterion 1's test was not seen to fail on the base and pass on the tip",
    )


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


def test_the_criteria_check_must_show_both_a_red_base_and_a_green_tip() -> None:
    for red, passed in ((True, False), (False, True), (False, False)):
        tried = CriterionCheck(criterion=1, red_on_base=red, green_on_tip=passed)
        record = with_landing(full(), checked=replace(CHECKED, criteria=(tried,)))
        assert green.reasons(record, ()) == (
            "criterion 1's test was not seen to fail on the base and pass on the tip",
        )


def test_a_newer_silent_persona_read_is_the_one_named_in_the_pull_request() -> None:
    record = full()
    sources = (
        Silent(name="merchant", why="no answer"),
        Silent(name="owner", why="seat unavailable"),
    )
    latest = replace(QUIET, silent=sources)
    criteria = replace(record.task.criteria, reads=(QUIET, QUIET, latest))
    record = replace(record, task=replace(record.task, criteria=criteria))
    assert green.reasons(record, ())[0] == (
        "the criteria were not read: the personas' read was started twice and nobody "
        "answered; no answer from merchant (no answer); no answer from owner (seat unavailable)"
    )


def test_a_criterion_uses_its_own_decision_to_explain_the_change() -> None:
    before = taken(1, "An unrelated choice", "use y", "lead")
    chosen = taken(2, "The model", "use Model X", "personas")
    choice = changed(3, "changed", 1, "Use Model X.", was="y", now="x", decision=2)
    record = full(decisions=(before, chosen, choice))
    assert green.reasons(record, ()) == (
        (
            "criterion 1 changed during the build: Use Model X, after decision 2 (The model), "
            'where the personas took "use Model X"'
        ),
    )


def test_a_shape_is_optional_when_the_settings_make_the_change_careful() -> None:
    record = full()
    no_shape = replace(record, task=replace(record.task, shape=None))
    malformed = careful.Seen(touched=True, base="", tip="[branch")
    local = careful.Seen(touched=True, base=None, tip="")
    assert careful.reasons(
        no_shape, careful.Edits(settings=malformed, local=local)
    ) == (
        (
            "the change leaves .lem/settings.toml in a form that does not read as TOML, so "
            "what it says is careful cannot be told"
        ),
        (
            "the change adds .lem/settings.local.toml, one machine's own settings, which git "
            "does not track: tracked, that machine's seats, naps and days the state keeps "
            "become every machine's"
        ),
    )
