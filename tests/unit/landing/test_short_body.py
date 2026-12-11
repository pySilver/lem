"""The short body of the pull request and of the merge review
(`docs/plans/2026-12-07-explainer-at-each-approval.md`, criterion 5, and criterion 10's part on a
body that Lem 0.4.26 wrote): the decision first, then at most five lines of results, then the
paths of the explainer pages from the repository's root, then the closed folds of the decisions,
with every decision that no person took in the fold "Decided without a person", by its line, and
none dropped; a decision Lem takes after the proposal goes into that fold by its line, also one
whose line an earlier decision has, and into a text of 0.4.26 under its heading, as before. The
body is a short frame (`docs/plans/2026-12-11-pull-request-text-fits-github-limit.md`, criteria
1 and 2): the request, the criteria, the checks, the notes and each decision's story are in the
details the merge agent reads, under the same head, and in no fold of the body.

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
