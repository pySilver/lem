"""The part of the pull request's body that names each file that lost a test
(`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, criterion 4, rule D and task 4): one line
for each file of the newest answered review's lowered bars with an entry of a removed test, whose
`what` opens with `removed test` (`bar.Group.removed`), with its count of removed tests and the
entry its line of the bar shows (`bar.Group.shown`: its first the review does not hold, else its
first), so that a rejected skip's reason in the same file is never hidden.

The lines go in a closed fold, one of the body's parts (`pr_text.parts`), so a body over GitHub's
limit names it (`pr_size.py`). The fold names the first `SHOWN` files and then the count of the
rest, whose lines the details hold (`pr_checks.lowered_lines`): a branch that deletes tests in 168
files, as the cut of 2026-12-08 did, keeps a body under GitHub's limit (must-fix 2 of review 1). A
review with no removed test, or no answered review, gives no fold (criterion 5).
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing import pr_checks, pr_folds
from lem.model.landing import bar, green_words
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Block, Lines
    from lem.records.record import Record

# The name of the part, as the body's fold says it and as a refusal of the body's size names it.
REMOVED = "Removed tests"
# The most files the fold names, each with its reason. A guess: 20 lines of some 430 characters
# (review 1's estimate of a line) are some 8,600 characters, an eighth of GitHub's limit.
SHOWN = 20
# The fold's last line past `SHOWN` files, by whether one file or more are left.
MORE = MappingProxyType(
    {
        True: "- 1 more file lost a test: the details name it",
        False: "- {0} more files lost a test: the details name each",
    }
)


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
    """The line of each of the first `SHOWN` files that lost a test, in the review's order, then
    the count of the rest; none with no answered review, and none when no file lost a test."""
    found = bar.listed(record.landing or Landing()) or ()
    lost = tuple(group for group in bar.grouped(found) if group.removed)
    shown = tuple(map(line_of, lost[:SHOWN]))
    rest = len(lost) - len(shown)
    return (*shown, more(rest)) if rest else shown


def more(rest: int) -> str:
    """The fold's last line: how many more files lost a test, which the details name."""
    return MORE[rest == 1].format(rest)


def folded_removed(record: Record) -> tuple[Block, ...]:
    """The body's part: the lines in a closed fold, or nothing."""
    shown = lines(record)
    return (pr_folds.fold(REMOVED, shown),) if shown else ()
