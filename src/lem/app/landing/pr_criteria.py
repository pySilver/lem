"""The request and the criteria in the proposal's details (`pr_text.details`,
`main:land.pr_text`, `criteria_lines`, `change_line`, `issue_line`): the owner's words, the issue
it came from, the track and why, each criterion with its case, what its tests gave and why the
newest answered review took each test's failure on the base as its proof or not, and each change
of a criterion during the build. The line of the issue is in the body of the pull request too
(`pr_text.issued`). The owner's merge page takes the same lines of the criteria
(`explainer_given.py`).

A test "passes on the branch, fails on the base commit" only when the check saw both and the
newest answered review said that its failure on the base shows the change's absence, the one
judgment that gives no reason of `model/landing/green_proof.reason`; else its line says "no
proof" with the review's why, or that no review judged it, in the words of that reason, so the
criteria never read a test as proved that the same pull request lists as not green
(`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`, question 9 of its plan talk).
Under that line stands the review's verdict on each run of the test, with its sentence of why."""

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
    from lem.records.red import Proved, RedTest

PROVED = "passes on the branch, fails on the base commit"
UNCHECKED = "not checked"
# A test the review took no proof from, with its why, and one no review judged
# (`green_proof.OTHER`, `green_proof.UNJUDGED`).
NO_PROOF = "no proof, {0}"
UNJUDGED = "no review said whether it failed on the base because the change is absent"
UNKEPT = "(the owner's words were not kept for this task)"
NO_REASON = "no reason is on record"
CHANGED = "Criteria that changed during the build, in the order of the record:"
REQUEST = "The request"
CRITERIA = "Acceptance criteria"
# The newest answered review's word on why one test of the proof on record failed on the base,
# under that test's line.
REVIEW_SHOWS = (
    "     - the review: yes, it fails on the base because the change is absent. {0}."
)
REVIEW_NO_PROOF = "     - the review: no, its failure on the base is no proof. {0}."
REVIEW_UNJUDGED = "     - the review: no review said why it fails on the base"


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


def judged(record: Record, run: RedTest) -> str | None:
    """Why the newest answered review took no proof from the test's run `run`, in the words of
    its reason (`green_proof.reason`); None when that gives no reason, as the review said that
    the failure on the base shows the change's absence."""
    verdicts = green_proof.verdicts(record)
    if green_proof.reason(run, verdicts) is None:
        return None
    said = verdicts.get(green_proof.evidence(run))
    return UNJUDGED if said is None else NO_PROOF.format(said.why.rstrip("."))


def gave(record: Record, number: int, test: CriterionTest) -> str:
    """What the check and the review gave the test `test` of the criterion `number`."""
    if not proved(record, number):
        return UNCHECKED
    runs = (
        run
        for run in green_proof.tests_of(record)
        if (run.criterion, run.command, run.files) == (number, test.command, test.files)
    )
    unproved = (judged(record, run) for run in runs)
    return next((why for why in unproved if why is not None), PROVED)


def review_line(said: Proved | None) -> str:
    """The line of the review's verdict on one test's failure on the base: yes or no with its
    sentence of why, or that no review judged it."""
    if said is None:
        return REVIEW_UNJUDGED
    why = said.why.strip().rstrip(".")
    return (REVIEW_SHOWS if said.shows else REVIEW_NO_PROOF).format(why)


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
    return tuple(review_line(said.get(key)) for key in runs)


def proof_lines(record: Record, criterion: Criterion) -> Lines:
    """Each test of one criterion with what the check and the review gave, and under it the
    review's verdict on why it failed on the base."""
    number = criterion.number
    said = green_proof.verdicts(record)
    return tuple(
        line
        for test in criterion.tests
        for line in (
            f"   - `{test.command}`: {gave(record, number, test)}",
            *verdict_lines(record, number, test, said),
        )
    )


def criterion_lines(record: Record, criterion: Criterion) -> Lines:
    """One criterion: its sentence, the steps of its case, each test with what the check and
    the review gave and the review's verdict on why it failed on the base, or why it has
    none."""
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
