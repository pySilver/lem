"""The reviewer's verdict on the proof of the criteria as a reason of green (`green.found`). Code
checks the exits (`checks_red.py`); the reviewer judges whether the base missed the behavior or
only a helper, and whether the branch ran the case. Each test takes one verdict, none extra, on
a resolution too; with none the proof is unknown and the request is not green.

`evidence` binds each verdict to the criterion, the command, the files, the base's exit and
whether the branch output was kept, never to the words. A failure on a covered tip cuts off
every earlier verdict (`fenced`) until a review, or a short read (`review.later_run`), answers.

`contract.mark` leaves tests out. `criteria_digest` keeps them, so a test edit alone gives the
server's front run back to the session (`front_round.py`).
"""

from collections import Counter
from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.model.landing import green_reason
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.model.landing.review_said import Said
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.red import Proved, RedTest
    from lem.records.task import Task

# The characters of a digest that a refusal names, and the words of the refusal of an answer
# that does not give one verdict for each test of the proof on record.
SHORT = 12
LACKS = "criterion {0}, `{1}`"
NONE_GIVEN = "the record gives no single verdict on the test of {0}"
UNKNOWN = (
    "the record gives a verdict on evidence that the proof on record does not hold: {0}"
)
FIX = (
    "read `proof` in the inputs of the brief again (lem land read {0} prints the brief of now) "
    'and give one {{"evidence": EVIDENCE, "shows": true or false, "why": ONE SENTENCE}} for '
    "each entry, with its `evidence` as the brief gives it"
)
# A test from which the review took no proof, in its own sentence with no full stop (a failure
# on the base for another reason, a skip on the branch), and one on which no review gave a
# verdict.
OTHER = "criterion {0}: no proof, {2} (`{1}`)"
UNJUDGED = (
    "criterion {0}: no review said whether its test `{1}` failed on the base because the "
    "change is absent"
)


def criteria_digest(task: Task) -> str:
    """The digest of the task's criteria with their tests: each criterion's number, sentence,
    case, chart, part, and its tests (command and files) or why it has none."""
    return files.digest(msgspec.json.encode(task.criteria.criteria))


def evidence(test: RedTest) -> str:
    """The digest of what binds the reviewer's verdict on one test's run: the criterion it
    holds, its command, the files of its line, its exit on the base, and whether the run kept
    what it printed on the branch."""
    kept = test.branch_output is not None
    read = (test.criterion, test.command, test.files, test.on_base, kept)
    return files.digest(msgspec.json.encode(read))


def fenced(record: Record) -> Moment | None:
    """Give the time a run failed before this pass on the same or covered tip (`checks.covered`),
    else None. No earlier review saw the later branch output, even when only filed items
    separate the tips.
    """
    criteria = record.task.criteria
    red, failed = criteria.red, criteria.failed
    if red is None or failed is None or not red.ok:
        return None
    checked = (record.landing or Landing()).checked
    tips = {red.inputs.tip, checked.tip if checked else red.inputs.tip}
    return failed.at if failed.tip in tips else None


def verdicts(record: Record) -> dict[str, Proved]:
    """The verdict on each test, by the digest of its evidence, of the newest answered review
    that binds the run on record: after a failed run on its tip (`fenced`), only a review
    answered after that failure, and none until one is."""
    since = fenced(record)
    answered = [
        one
        for one in (record.landing or Landing()).reviews
        if one.answered and (since is None or one.at > since)
    ]
    if not answered:
        return {}
    return {one.evidence: one for one in answered[-1].proof}


def reason(test: RedTest, verdict: Mapping[str, Proved]) -> green_reason.Reason | None:
    """The reason of one test, by the review's verdict on its evidence: none when the review
    said that its failure on the base shows the change's absence."""
    subject = str(test.criterion)
    said = verdict.get(evidence(test))
    if said is None:
        text = UNJUDGED.format(test.criterion, test.command)
        return green_reason.made("base-failure", text, subject, facts=(test.command,))
    if said.shows:
        return None
    text = OTHER.format(test.criterion, test.command, said.why.rstrip("."))
    return green_reason.made(
        "base-failure", text, subject, facts=(test.command, said.why)
    )


def tests_of(record: Record) -> tuple[RedTest, ...]:
    """The tests of the proof on record; none before a run."""
    red = record.task.criteria.red
    return red.tests if red else ()


def reasons(record: Record) -> tuple[green_reason.Reason, ...]:
    """The reason of each test of the run on record whose failure on the base the newest
    answered review that binds it (`verdicts`) did not say shows the change's absence, one
    time for each evidence: the same line two times under one criterion is one question, with
    one verdict. A criterion with no test has no test in the run."""
    said = verdicts(record)
    asked = {evidence(one): one for one in tests_of(record)}
    found = (reason(test, said) for test in asked.values())
    return tuple(one for one in found if one is not None)


def unanswered(asked: Mapping[str, RedTest], given: Counter[str]) -> str | None:
    """What the verdicts `given`, counted by evidence, lack against the tests `asked`, by
    their evidence: a test with none or with two, then evidence that is not there."""
    unsaid = [
        LACKS.format(one.criterion, one.command)
        for key, one in asked.items()
        if given[key] != 1
    ]
    if unsaid:
        return NONE_GIVEN.format("; ".join(unsaid))
    unknown = sorted(key[:SHORT] for key in given if key not in asked)
    return UNKNOWN.format(", ".join(unknown)) if unknown else None


def refused(said: Said, record: Record) -> Refusal | None:
    """Why an answered review does not give one verdict for each test of the proof on record,
    by its evidence, or gives one for evidence that is not there; None for a silent attempt,
    and for an answer that holds each once."""
    if not said.answered:
        return None
    asked = {evidence(one): one for one in tests_of(record)}
    given = Counter(one.evidence for one in said.proof)
    why = unanswered(asked, given)
    if why is None:
        return None
    return Refusal("proof", why, FIX.format(record.task.slug))
