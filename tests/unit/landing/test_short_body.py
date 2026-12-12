"""The short body of the pull request (`docs/plans/2026-12-07-explainer-at-each-approval.md`,
criterion 5) on either track: every decision that no person took in the fold "Decided without a
person", each of the owner's in the fold "Decided with the owner", by its line, and none
dropped, with its story in the details the merge agent reads
(`docs/plans/2026-12-11-pull-request-text-fits-github-limit.md`); a decision Lem takes after the
proposal goes into that fold by its line.

Of `docs/plans/2026-12-09-second-look-opens-with-what-changed.md`: a criterion's test reads as
proved only when the newest answered review said that its failure on the base shows the change
(criterion 1), and a decision of any level but the owner's, taken after the proposal, goes into
that fold too (criterion 2)."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.landing import (
    merge_notes,
    merge_picks,
    pr_criteria,
    pr_decisions,
    pr_stories,
    pr_text,
)
from lem.kernel.errors import Refusal
from lem.model.landing import green_proof, propose, propose_careful, propose_notes
from lem.model.landing.propose_facts import Facts
from lem.records.decisions import Breaker, Taken
from lem.records.red import Inputs, Proved, Red, RedTest
from unit.landing.proposals import (
    FULL_NOTES,
    TESTED,
    breaker,
    full,
    picked,
    small,
    taken,
)
from unit.landing.worlds import BASE, REVIEWED, TIP, world

if TYPE_CHECKING:
    from lem.records.record import Record

WITHOUT = "<details><summary>Decided without a person</summary>"
WITH = "<details><summary>Decided with the owner</summary>"
NOTES = FULL_NOTES.replace(
    "## Decisions\n\nnone",
    "## Decisions\n\n- The lead's careful call: careful, because the note reaches the export.",
)
NOTED = "- The lead's careful call: careful, because the note reaches the export."


def proposal_of(record: Record, facts: Facts) -> propose.Proposal:
    """A proposal of `record`."""
    careful = propose_careful.why(record, facts)
    notes = propose_notes.parsed(facts.notes)
    assert not isinstance(notes, Refusal)
    return propose.Proposal(
        push=False,
        proposed=propose.made(record, world(), careful),
        careful=careful,
        notes=notes,
    )


def body_of(record: Record, facts: Facts) -> str:
    """The pull request's body of a proposal of `record`."""
    return pr_text.body(record, proposal_of(record, facts), facts)


def details_of(record: Record, facts: Facts) -> str:
    """The details of a proposal of `record`, which the merge agent reads beside the body."""
    return pr_text.details(record, proposal_of(record, facts), facts)


def fold_of(lines: list[str], opening: str) -> list[str]:
    """The lines inside the fold that opens with `opening`, past each fold inside it, with
    no blank line at either end."""
    start = lines.index(opening)
    depth = 0
    for place, line in enumerate(lines[start:], start=start):
        depth += line.startswith("<details")
        depth -= line == "</details>"
        if not depth:
            inside = lines[start + 1 : place]
            assert inside[0] == inside[-1] == "", opening
            return inside[1:-1]
    raise AssertionError(opening)


def mixed() -> tuple[Breaker | Taken, ...]:
    """A stop of the breaker and a decision of each level, some with a story."""
    return (
        breaker(1),
        taken(2, "Email the merchants", "send nothing", "owner", breaker=1),
        picked(3, "Where the word goes", "the first line"),
        taken(4, "Which module", "a new one", "lead"),
        picked(5, "Keep the empty cell?", "Yes", "lem"),
        taken(6, "Which order", "by date", "experts"),
        taken(7, "Who merges the task", "the owner", "owner", words="go alone"),
        picked(8, "The track", "standard", "gate"),
    )


def test_no_decision_leaves_the_body_on_either_track_and_each_sits_in_its_fold() -> (
    None
):
    for record, notes in (
        (full(decisions=mixed()), NOTES),
        (small(decisions=mixed()), "none\n"),
    ):
        lines = body_of(record, Facts(notes=notes)).splitlines()
        details = details_of(record, Facts(notes=notes)).splitlines()
        without, owners = fold_of(lines, WITHOUT), fold_of(lines, WITH)
        for found in record.task.decisions:
            if isinstance(found, Breaker):
                assert pr_decisions.breaker_line(record.task, found) in owners
                continue
            assert isinstance(found, Taken)
            line = pr_decisions.line_of(found, "agent")
            assert line in (owners if found.by == "owner" else without), line
            assert lines.count(line) == 1, line
            # its story is out of the body, and in the details where one is stored
            story = pr_stories.story_lines(found)[1]
            assert story not in lines, story
            assert (story in details) == (found.story is not None), story
        assert "none" not in without


def lem_pick(number: int, what: str = "Keep the empty cell?") -> Taken:
    """A decision Lem took for the owner, with its story."""
    return picked(number, what, "Yes", "lem")


def test_criterion_5_a_decision_after_the_proposal_goes_into_the_fold_as_its_line() -> (
    None
):
    before = full()
    body = body_of(before, Facts(notes=NOTES))
    after = full(decisions=(lem_pick(1),))
    edited = merge_notes.body_of(body, after, None)
    assert edited is not None
    lines = edited.splitlines()
    inside = fold_of(lines, WITHOUT)
    (line,) = merge_picks.lines(after)
    assert inside[0] == line
    assert "none" not in inside
    # its line alone: the story stays in the record, where the merge agent reads it
    assert "its story" not in edited
    assert "**Why it could happen:**" not in edited
    assert inside.index(line) < inside.index(NOTED)
    later = full(decisions=(lem_pick(1), lem_pick(2, "Sort the export by date?")))
    again = merge_notes.body_of(edited, later, None)
    assert again is not None
    inside = fold_of(again.splitlines(), WITHOUT)
    second = merge_picks.lines(later)[1]
    assert inside.index(second) > inside.index(NOTED)
    assert "its story" not in again
    assert merge_notes.body_of(again, later, None) is None
    # Yes, No, then Yes again for the same reason: the second Yes gets a line of its own,
    # after the No (decision 23)
    no = picked(3, "Keep the empty cell?", "No", "lem")
    turned = full(decisions=(*later.task.decisions, no, lem_pick(4)))
    yes, _, said_no, yes_again = merge_picks.lines(turned)
    assert yes_again == yes
    last = merge_notes.body_of(again, turned, None)
    assert last is not None
    inside = fold_of(last.splitlines(), WITHOUT)
    assert inside.count(yes) == 2
    assert inside.index(said_no) < len(inside) - 1 - inside[::-1].index(yes)
    assert merge_notes.body_of(last, turned, None) is None


def test_criterion_2_a_decision_of_the_lead_after_the_proposal_goes_into_the_fold() -> (
    None
):
    body = body_of(full(), Facts(notes=NOTES))
    after = full(decisions=(picked(1, "Where a date is cut", "at the day", "lead"),))
    edited = merge_notes.body_of(body, after, None)
    assert edited is not None
    (lead,) = after.task.decisions
    assert isinstance(lead, Taken)
    line = pr_decisions.line_of(lead, merge_picks.one_lab_of(after))
    assert line in fold_of(edited.splitlines(), WITHOUT)


RUN = RedTest(
    criterion=1, command="sh tests/t.sh", files=("tests/t.sh",), on_branch=0, on_base=1
)


def proof_of(*verdicts: Proved) -> Record:
    """The task whose criterion 1 the checks saw fail on the base and pass on the tip, by
    the run `RUN`, and whose newest answered review gave `verdicts`."""
    record = full()
    red = Red(
        ok=True, at=MOMENT, digest="r", inputs=Inputs(tip=TIP, base=BASE), tests=(RUN,)
    )
    criteria = replace(record.task.criteria, red=red)
    assert record.landing is not None
    landing = replace(record.landing, reviews=(replace(REVIEWED, proof=verdicts),))
    return replace(
        record, task=replace(record.task, criteria=criteria), landing=landing
    )


def judged(*, shows: bool) -> Proved:
    """The review's verdict on `RUN`."""
    return Proved(evidence=green_proof.evidence(RUN), shows=shows, why="SAID")


@pytest.mark.parametrize(
    ("verdicts", "proved"),
    [
        ((judged(shows=True),), True),
        ((judged(shows=False),), False),
        ((), False),
    ],
    ids=["the review took the proof", "the review took none", "no review judged it"],
)
def test_criterion_1_a_test_reads_as_proved_only_when_the_review_took_its_proof(
    verdicts: tuple[Proved, ...], *, proved: bool
) -> None:
    record = proof_of(*verdicts)
    line = pr_criteria.criterion_lines(record, TESTED)[1]
    assert (pr_criteria.PROVED in line) == proved
    assert (not green_proof.reasons(record)) == proved
    if verdicts and not proved:
        assert "SAID" in line
