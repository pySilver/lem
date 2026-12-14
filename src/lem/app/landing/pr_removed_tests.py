"""The part of the pull request's body that names each file that lost a test
(`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, criterion 4, rule D and task 4): one line
for each file of the newest answered review's lowered bars with an entry of a removed test, whose
`what` opens with `removed test` (`bar.Group.removed`), with its count of removed tests and the
entry its line of the bar shows (`bar.Group.shown`: its first the review does not hold, else its
first), so that a rejected skip's reason in the same file is never hidden.

The lines go in a closed fold, one of the body's parts (`pr_text.parts`), so a body over GitHub's
limit names it (`pr_size.py`). A review with no removed test, or no answered review, gives no
fold (criterion 5).
"""

from typing import TYPE_CHECKING

from lem.app.landing import pr_checks, pr_folds
from lem.model.landing import bar, green_words
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Block, Lines
    from lem.records.record import Record

# The name of the part, as the body's fold says it and as a refusal of the body's size names it.
REMOVED = "Removed tests"


def line_of(group: bar.Group) -> str:
    """One file that lost a test: its path and its count of removed tests, then what the entry
    its line of the bar shows is, the builder's reason and the review's verdict and sentence."""
    shown = group.shown
    why = green_words.reason(shown.reason or bar.NO_REASON)
    verdict = pr_checks.VERDICTS[shown.holds]
    lead = f"- `{group.name}` ({tests_of(group)})"
    return f"{lead}: {shown.what}: {why}. The review: {verdict}: {shown.why}"


def tests_of(group: bar.Group) -> str:
    """How many tests a file lost."""
    count = len(group.removed)
    return "1 removed test" if count == 1 else f"{count} removed tests"


def lines(record: Record) -> Lines:
    """The line of each file that lost a test, in the review's order; none with no answered
    review, and none when no file lost a test."""
    found = bar.listed(record.landing or Landing()) or ()
    return tuple(line_of(group) for group in bar.grouped(found) if group.removed)


def folded_removed(record: Record) -> tuple[Block, ...]:
    """The body's part: the lines in a closed fold, or nothing."""
    shown = lines(record)
    return (pr_folds.fold(REMOVED, shown),) if shown else ()
