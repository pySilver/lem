"""The request and the criteria in the proposal's details (`pr_text.details`,
`main:land.pr_text`, `criteria_lines`, `change_line`, `issue_line`): the owner's words, the issue
it came from, the track and why, each criterion with its case, what its tests gave and why the
newest answered review took each test's failure on the base as its proof or not, and each change
of a criterion during the build. The line of the issue is in the body of the pull request too
(`pr_text.issued`)."""

from typing import TYPE_CHECKING

from lem.app.landing import pr_changes, pr_folds
from lem.model.criteria import load_part
from lem.model.landing import green_proof
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.app.landing.pr_inputs import Block, Lines
    from lem.records.criterion import Criterion, CriterionTest
    from lem.records.record import Record
    from lem.records.red import Proved

PROVED = "passes on the branch, fails on the base commit"
UNKEPT = "(the owner's words were not kept for this task)"
NO_REASON = "no reason is on record"
CHANGED = "Criteria that changed during the build, in the order of the record:"
REQUEST = "The request"
CRITERIA = "Acceptance criteria"
# The newest answered review's word on why one test of the proof on record failed on the base,
# under that test's line.
SHOWS = (
    "     - the review: yes, it fails on the base because the change is absent. {0}."
)
NO_PROOF = "     - the review: no, its failure on the base is no proof. {0}."
UNJUDGED = "     - the review: no review said why it fails on the base"


def issue(record: Record) -> Lines:
    """The line `Issue: #42` of a task from an issue of GitHub, which links the two both ways
    and is no word that closes it; none for another task."""
    ticket = record.task.ticket
    if ticket is not None and ticket.tracker == "github" and ticket.id.startswith("#"):
        return (f"Issue: {ticket.id}",)
    return ()


def request(record: Record) -> Block:
    """The fold of the request in the owner's words, and the line of its issue under it
    (`issue`)."""
    words = record.task.ask.strip() or UNKEPT
    quoted = tuple(f"> {line}" for line in words.splitlines())
    linked = issue(record)
    shown: Lines = ("", *linked) if linked else ()
    return pr_folds.fold(REQUEST, (*quoted, *shown))


def proved(record: Record, number: int) -> bool:
    """Whether the checks saw the criterion's tests fail on the base and pass on the tip."""
    checked = (record.landing or Landing()).checked
    if checked is None or checked.criteria_digest != record.task.criteria.digest:
        return False
    runs = checked.criteria
    matching = [run for run in runs if run.criterion == number]
    return bool(matching) and all(
        run.red_on_base and run.green_on_tip for run in matching
    )


def judged(said: Proved | None) -> str:
    """The line of the review's verdict on one test's failure on the base: yes or no with its
    sentence of why, or that no review judged it."""
    if said is None:
        return UNJUDGED
    why = said.why.strip().rstrip(".")
    return (SHOWS if said.shows else NO_PROOF).format(why)


def verdict_lines(
    record: Record, number: int, test: CriterionTest, said: Mapping[str, Proved]
) -> Lines:
    """Under one test of criterion `number`, the review's verdict on each run of it in the
    proof on record, one time for each evidence; none before a run."""
    runs = {
        green_proof.evidence(one): one
        for one in green_proof.tests_of(record)
        if one.criterion == number and one.command == test.command
    }
    return tuple(judged(said.get(key)) for key in runs)


def proof_lines(record: Record, criterion: Criterion) -> Lines:
    """Each test of one criterion with what the check gave, and under it the review's verdict
    on why it failed on the base."""
    gave = PROVED if proved(record, criterion.number) else "not checked"
    said = green_proof.verdicts(record)
    return tuple(
        line
        for test in criterion.tests
        for line in (
            f"   - `{test.command}`: {gave}",
            *verdict_lines(record, criterion.number, test, said),
        )
    )


def criterion_lines(record: Record, criterion: Criterion) -> Lines:
    """One criterion: its sentence, the steps of its case, each test with what the check
    gave and the review's verdict on why it failed on the base, or why it has none."""
    steps = tuple(f"   {step}" for step in criterion.case)
    tests = proof_lines(record, criterion)
    untested = (f"   - no test: {criterion.no_test}",) if criterion.no_test else ()
    first = f"{criterion.number}. {criterion.text}"
    return (first, *steps, *tests, *untested)


def listed(record: Record) -> Lines:
    """Each criterion with its lines, then each change of a criterion in the order of the
    record."""
    criteria = record.task.criteria.criteria
    lines = tuple(line for found in criteria for line in criterion_lines(record, found))
    changes = pr_changes.lines(record)
    return (*lines, *(("", CHANGED, "", *changes) if changes else ()))


def full(record: Record) -> Block:
    """The fold of the standard track's criteria, the changes of the build under them, and
    the load the owner approved."""
    why = record.task.criteria.why or NO_REASON
    load = load_part.approved(record.task)
    loaded = ("", f"The load you approved: {load}") if load else ()
    lines = (f"The standard track, because {why}", "", *listed(record), *loaded)
    return pr_folds.fold(CRITERIA, lines)
