"""Green: each of the seven conditions, the reason each unmet one gives in the words of today's
pull request (`main:tests/unit/test_land_text.py`), and the careful call that makes a fast task
a person's to read."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.app.landing import pr_checks
from lem.model.landing import (
    careful,
    green,
    green_owner,
    propose,
    propose_careful,
)
from lem.records.decisions import Answered
from lem.records.landing.checks import CriterionCheck
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts, Named
from lem.records.task import Shape
from unit.landing.proposals import (
    FACTS,
    LATER,
    QUIET,
    approval,
    changed,
    full,
    picked,
    read,
    small,
    taken,
    with_landing,
)
from unit.landing.worlds import CHECKED, MOMENT, REVIEWED, RULES, world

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


def test_a_criterion_the_build_changed_is_not_green_with_its_reason() -> None:
    moved = changed(
        1,
        "changed",
        1,
        "y is taken by another file.",
        was="The file holds the word y.",
        now="The file holds the word the owner asked for.",
        by="personas",
        said="Both personas picked x.",
    )
    [reason] = green.reasons(full(decisions=(moved,)), ())
    assert reason == "criterion 1 changed during the build: y is taken by another file."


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


def test_two_reads_nobody_answered_are_not_green_with_that_reason_first() -> None:
    record = full()
    quiet = replace(record.task.criteria, reads=(QUIET, QUIET))
    record = replace(record, task=replace(record.task, criteria=quiet))
    pick = picked(1, "Where", "a")
    record = replace(record, task=replace(record.task, decisions=(pick,)))
    found = green.reasons(record, ())
    assert found[0] == (
        "the criteria were not read: the personas' read was started twice and nobody "
        "answered; no answer from the buyer, opus (the model was at capacity)"
    )
    once = replace(record.task.criteria, reads=(read(), QUIET))
    assert not green.reasons(
        replace(record, task=replace(record.task, criteria=once)), ()
    )[0].startswith("the criteria were not read")


def test_a_lowered_bar_is_not_green_unless_the_review_holds_its_reason() -> None:
    lowered = Named(
        name="tests/t.py",
        line=4,
        what="a test removed",
        reason="it tested a dead flag.",
        holds=False,
        why="the flag still ships in 2.1.",
    )
    checked = replace(CHECKED, own_checks=True)
    review = replace(REVIEWED, lowered=(lowered,))
    found = green.reasons(with_landing(small(), checked=checked, reviews=(review,)), ())
    assert found == (
        (
            "the checks came with this change: the main checkout's settings name no command "
            "of the checks, and the branch's .lem/settings.toml brings . Read the checks once: "
            "every later task is checked by them"
        ),
        (
            "the bar is lower in `tests/t.py` (a test removed). The builder: it tested a dead "
            "flag. The review: the flag still ships in 2.1."
        ),
    )
    # a word with no verdict leaves the reason the owner's to read
    unjudged = replace(review, lowered=(replace(lowered, holds=None),))
    [said] = green.reasons(with_landing(small(), reviews=(unjudged,)), ())
    assert said.endswith("The review: the flag still ships in 2.1.")
    held = replace(lowered, holds=True, why="the flag is gone; fine.")
    for track in (small(), full()):
        kept = replace(review, lowered=(held,))
        assert not green.reasons(with_landing(track, reviews=(kept,)), ())
        # a file with one reason held and one not is one reason at the head, which names
        # the file; the body's line of the file carries the sentence of the one not held
        both = replace(review, lowered=(held, lowered))
        mixed = with_landing(track, reviews=(both,))
        [one] = green.reasons(mixed, ())
        assert "`tests/t.py`" in one
        [line] = [
            each
            for each in pr_checks.lowered_lines(mixed.landing or Landing())
            if "tests/t.py" in each
        ]
        assert line.endswith("the flag still ships in 2.1.")
    red = green.reasons(
        with_landing(small(), checked=replace(CHECKED, outcome="red")), ()
    )
    assert red == ("the checks did not pass",)


def test_a_review_that_left_a_must_fix_or_that_nobody_answered_is_not_green() -> None:
    left = replace(REVIEWED, findings=(), counts=Counts(must_fix=1), to_file=())
    assert green.reasons(with_landing(small(), reviews=(left,)), ()) == (
        "the review left 1 must-fix",
    )
    two = (left, replace(left, attempt=2))
    assert green.reasons(with_landing(small(), reviews=two), ()) == (
        "two rounds reviewed it: the last one left 1 must-fix",
    )
    silent = replace(REVIEWED, answered=())
    assert green.reasons(with_landing(small(), reviews=(silent, silent)), ()) == (
        "not reviewed: the review was started twice and no source answered",
    )
    assert green.reasons(with_landing(small(), reviews=()), ()) == (
        "no review read the change",
    )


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


def test_two_silent_attempts_after_a_review_of_another_tip_are_not_green() -> None:
    older = replace(REVIEWED, tip="9" * 40)
    silent = replace(REVIEWED, attempt=2, answered=())
    record = with_landing(small(), reviews=(older, silent, replace(silent, attempt=3)))
    assert green.reasons(record, ()) == (
        "not reviewed: the review was started twice and no source answered",
    )


def test_the_criteria_check_must_show_both_a_red_base_and_a_green_tip() -> None:
    for red, passed in ((True, False), (False, True), (False, False)):
        tried = CriterionCheck(criterion=1, red_on_base=red, green_on_tip=passed)
        record = with_landing(full(), checked=replace(CHECKED, criteria=(tried,)))
        assert green.reasons(record, ()) == (
            "criterion 1's test was not seen to fail on the base and pass on the tip",
        )


def test_the_last_approval_names_its_day_and_how_it_came_without_the_owner() -> None:
    record = full()
    approvals = (approval(at=MOMENT), approval("alone", number=2, at=LATER))
    criteria = replace(record.task.criteria, approvals=approvals)
    task = replace(record.task, criteria=criteria, shape=None)
    [found] = green_owner.approval(task)
    assert found.text == (
        f"the owner did not approve the criteria: they were approved on {LATER.date()} "
        "while the task ran without the owner"
    )
    assert (found.key.kind, found.key.subject) == ("approved-alone", "2")
    assert found.key.facts is not None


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
