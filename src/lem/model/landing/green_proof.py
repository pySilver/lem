"""The reviewer's verdict on the proof of the criteria as a reason of green (`green.found`): each
test of the run on record whose failure on the base the newest answered review did not say shows
that the behavior the change adds is absent, or whose branch output it read as no run.

Code holds the exact gate of the proof (the test ran on both sides, its exits, `checks_red.py`);
whether its failure on the base is the expected one is the reviewer's judgment. The base with
the test files laid over it differs from the tip only by the branch's change, so a failure there
that the tip does not have comes from the change's absence; what the reviewer judges is whether
it is the behavior under test or a missing support of the test (a helper the line does not name,
a selector that ran nothing). That depends on the test, its line and the criterion it holds, not
on the words of one run. The reviewer reads too what the test printed on the branch, and takes
no proof from a test that it shows was skipped or ran no case. So the verdict is bound by its
digest (`evidence`) to the criterion, the command, the files of its line, its exit on the base
and whether the run kept the test's branch output: one command under two criteria is judged for
each criterion's own behavior, so each has its own verdict. A run with the same five keeps it,
after a clean rebase too, and when a run on the same tip replaces the proof on record; a changed
line or another exit drops it. Once a run failed on a tip, a later run that holds on that tip, or
on a tip the same passed checks cover, is bound by no verdict given before that failure, whatever
its digest: the newest review answered after it binds, the short read of what the later run
printed on the branch (`review.later_run`) among them, and until one answers each test is
unknown (`fenced`). The words of both sides are kept and given to the reviewer
(`app/landing/checks_red_words.py`), and are no part of the digest, since they change from run
to run; whether the branch output was
kept is, so that a verdict given on a run of the release before, which kept none, binds no run
that keeps one. A review of the release before gave no
verdict: each test is then unknown, and not green until the next review.

An answered review must hold one verdict for each test of the proof on record, and none for
evidence that is not there (`refused`, which `read --record` applies): an agent that forgot a
line is told so at once, and the task does not go to the owner for it. A silent attempt holds
none, as it holds no word on the bar; a read of a conflict's resolution holds them all, since
the proof ran again on the new base.

The known limits: when a test's exit on the base changes between two runs and no new review
comes (a clean rebase carries the review), the request is not green with the reason that no
review judged the test, which is the safe side. And a clean rebase carries the verdicts to the
new run's branch output, which no review read: a skip that the base brought is not seen there.

The owner's approval and the merge agent's read keep the digest of the criteria with their tests
at the moment of the authority (`criteria_digest`), and the server's run of the front of the merge
line is the server's only while the digest of now is the same (`front_round.py`): `contract.mark`
holds no test, and an edit of only the tests is taken with no new approval
(`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, decision 19).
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
    """When the run of the criteria's tests on record holds after an earlier run failed on its
    tip or on the checked tip (a tip that only adds the items `file` committed after the
    checked one is covered by the same checks, `checks.covered`), the moment that failure was
    written: no review before it read what the later run printed on the branch. None
    otherwise: no failure on record, one of another tip, or the run on record is the failed
    one."""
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
