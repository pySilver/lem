"""The reviewer's verdict on the proof of the criteria as a reason of green (`green.found`): each
test of the run on record whose failure on the base the newest answered review did not say shows
that the behavior the change adds is absent.

Code holds the exact gate of the proof (the test ran on both sides, its exits, `checks_red.py`);
whether its failure on the base is the expected one is the reviewer's judgment. The base with
the test files laid over it differs from the tip only by the branch's change, so a failure there
that the tip does not have comes from the change's absence; what the reviewer judges is whether
it is the behavior under test or a missing support of the test (a helper the line does not name,
a selector that ran nothing). That depends on the test and its line, not on the words of one
run. So the verdict is bound by its digest (`evidence`) to the command, the files of its line
and its exit on the base: a run with the same three keeps it, after a clean rebase too, and
when a run on the same tip replaces the proof on record; a changed line or another exit drops
it. The words are kept and given to the reviewer (`app/landing/checks_red_words.py`), and are
no part of the digest. A review of the release before gave no verdict: each test is then
unknown, and not green until the next review.

The known limit: when a test's exit on the base changes between two runs and no new review
comes (a clean rebase carries the review), the request is not green with the reason that no
review judged the test, which is the safe side.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.model.landing import green_reason
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.records.record import Record
    from lem.records.red import Proved, RedTest

# A test whose failure on the base the review judged not to show the change's absence, and one
# on which no review gave a verdict.
OTHER = "criterion {0}: its test `{1}` failed on the base for another reason: {2}"
UNJUDGED = (
    "criterion {0}: no review said whether its test `{1}` failed on the base because the "
    "change is absent"
)


def evidence(test: RedTest) -> str:
    """The digest of what binds the reviewer's verdict on one test's run on the base: its
    command, the files of its line, and its exit there."""
    read = (test.command, test.files, test.on_base)
    return files.digest(msgspec.json.encode(read))


def verdicts(landing: Landing) -> dict[str, Proved]:
    """The newest answered review's verdict on each test, by the digest of its evidence."""
    answered = [one for one in landing.reviews if one.answered]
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
    text = OTHER.format(test.criterion, test.command, said.why)
    return green_reason.made(
        "base-failure", text, subject, facts=(test.command, said.why)
    )


def reasons(record: Record) -> tuple[green_reason.Reason, ...]:
    """The reason of each test of the run on record whose failure on the base the newest
    answered review did not say shows the change's absence. A criterion with no test has no
    test in the run."""
    red = record.task.criteria.red
    if red is None:
        return ()
    said = verdicts(record.landing or Landing())
    found = (reason(test, said) for test in red.tests)
    return tuple(one for one in found if one is not None)
