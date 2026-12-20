"""The reviewer's verdict on the proof of the criteria as a reason of green (`green.found`). Code
checks the exits (`checks_red.py`); the reviewer judges whether the base missed the behavior or
only a helper, and whether the branch ran the case. Each test takes one verdict, none extra, on
a resolution too; with none the proof is unknown and the request is not green.

`evidence` binds each verdict to the criterion, the command, the files, the base's exit,
whether the branch output was kept and the masked digest of that output; `plain`, the key the
release before reads, leaves the digest out. A failure on a covered tip cuts off every earlier
verdict (`fenced`), and a test whose output changed finds none (`unbound`), until a review, or
a short read (`review.later_run`), answers.

`contract.mark` leaves tests out. `criteria_digest` keeps them, so a test edit alone gives the
server's front run back to the session (`front_round.py`).
"""

from collections import Counter
from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.model.criteria import load_part
from lem.model.landing import green_reason
from lem.records.landing.record import Landing
from lem.records.red import Proved

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from lem.model.landing.review_said import Judged, Said
    from lem.records.base import Moment
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record
    from lem.records.red import Red, RedTest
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
    """The reviewer checks the approved load as a criterion. Keep the digest of
    the criteria and tests alone when the task has no load to meet."""
    criteria = task.criteria.criteria
    load = load_part.approved(task)
    if load_part.numbers(load):
        return files.digest(msgspec.json.encode((criteria, load)))
    return files.digest(msgspec.json.encode(criteria))


def evidence(test: RedTest) -> str:
    """The digest of what binds the reviewer's verdict on one test's run: the facts of `plain`
    and the masked digest of what the test printed on the branch, so that a verdict on one
    output does not count for another; `plain` for a run of the release before, with none."""
    if test.branch_digest is None:
        return plain(test)
    read = (*facts_of(test), test.branch_digest)
    return files.digest(msgspec.json.encode(read))


def plain(test: RedTest) -> str:
    """The digest of a test's facts, bound to no output: the key of a verdict that the
    release before computes and reads (`Proved.evidence`)."""
    return files.digest(msgspec.json.encode(facts_of(test)))


def facts_of(test: RedTest) -> tuple[object, ...]:
    """The criterion a test holds, its command, the files of its line, its exit on the base,
    and whether the run kept what it printed on the branch."""
    kept = test.branch_output is not None
    return (test.criterion, test.command, test.files, test.on_base, kept)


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
    return keyed(answered[-1].proof)


def keyed(proof: Iterable[Proved]) -> dict[str, Proved]:
    """Each verdict by the evidence it binds: that of the output it read where it has one,
    else the evidence with no output (`plain`), of a test whose run had no digest or of a
    verdict written before the digest, which no test with a digest matches."""
    return {one.output_evidence or one.evidence: one for one in proof}


def unbound(red: Red, review: Reviewed) -> bool:
    """Whether the review gave verdicts and the run, which holds, has a test whose evidence
    none of them binds: what it printed is not what the review read."""
    bound = keyed(review.proof)
    if not red.ok or not bound:
        return False
    return any(evidence(one) not in bound for one in red.tests)


def written(said: Said, record: Record) -> tuple[Proved, ...]:
    """The verdicts of an answer to keep, each on the test whose evidence the brief gave it:
    the key with no output in `evidence`, which the release before reads, and the key of the
    output in `output_evidence` when that test's run has a digest; an answer on evidence the
    run does not hold keeps that evidence alone."""
    asked = {evidence(one): one for one in tests_of(record)}
    pairs = ((one, asked.get(one.evidence)) for one in said.proof)
    return tuple(proved(one, test) for one, test in pairs)


def proved(judged: Judged, test: RedTest | None) -> Proved:
    """One verdict to keep, given on `test`: by both keys when its run has a digest."""
    if test is None or test.branch_digest is None:
        return Proved(evidence=judged.evidence, shows=judged.shows, why=judged.why)
    return Proved(
        evidence=plain(test),
        output_evidence=judged.evidence,
        shows=judged.shows,
        why=judged.why,
    )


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
