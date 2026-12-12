"""The part of the pull request that lists each criterion's test the base broke and the landing
repaired (`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, criterion 8, task 3
and questions 7 and 8 of its plan talk), in two places.

The body holds a few lines for each test, whatever the size of its diff: the criterion's number
and text, its command, the base commit whose run named it, and each of its files and each file
a repair added to its line, with the lines added and removed. It is one of the body's parts
(`pr_text.parts`), so a body over GitHub's limit names it. The details, which the merge agent
reads (`merge_facts.texts_of`, `pull_request_details`), hold the same lines and, in a closed
fold, the diff of each test's files from the base the request lands on to its tip (`git diff
BASE...TIP -- FILES`): the whole test as the task holds it against that base, which starts from
no commit of the branch, so no rebase and no resolution of a conflict cuts a part of it.

The tests come from the landing's record (`Landing.base_broken`, `model/landing/repaired.py`),
and their diffs from the proposal's facts (`Facts.repaired`, gathered by `diffs`). A task with no
named test has no such part.
"""

from typing import TYPE_CHECKING

from lem.app.landing import pr_folds
from lem.app.landing.pr_inputs import Block
from lem.model.criteria.literal import fenced
from lem.model.landing import repaired

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.pr_inputs import Lines
    from lem.model.landing.propose_facts import Facts, FileDiff
    from lem.ports.git import Git
    from lem.records.record import Record

SHORT = 9
# The name of the part, as the body's lead line and the details' fold say it, and as a refusal
# of the body's size names it.
PART = "Criterion tests the base broke"
LEAD = (
    f"**{PART}**, each repaired in this landing; the details hold the diff of each from the "
    "base this request lands on:"
)
DIFF_LEAD = (
    "The diff of criterion {0}'s test `{1}` from the base this request lands on:"
)
ADDED = ", added to its line by the repair"
GONE = "; no longer on its criterion's test lines"
NONE = "no change against the base"


def diffs(
    git: Git, where: Path, commits: tuple[str, str], record: Record
) -> tuple[FileDiff, ...]:
    """The diff of each file of the named tests, from the merge base of the request's base
    with its tip to the tip (`commits`, `propose_seen.span`): one `git diff` of the range,
    split by file; none, and no call of git, for a task with no named test."""
    paths = repaired.paths(record)
    if not paths:
        return ()
    return repaired.split(git.patch(where, *commits), paths)


def diff_of(facts: Facts, path: str) -> str:
    """The diff of `path` among the proposal's facts, empty when it has none."""
    return next((one.diff for one in facts.repaired if one.path == path), "")


def file_line(facts: Facts, path: str, how: str) -> str:
    """The line of one file of a named test: its path, how it came onto the line, and the
    lines its diff adds and removes."""
    plus, minus = repaired.counted(diff_of(facts, path))
    if not plus and not minus:
        return f"  - `{path}`{how}: {NONE}"
    lines = "line" if plus == 1 else "lines"
    return f"  - `{path}`{how}: {plus} {lines} added, {minus} removed"


def test_line(record: Record, test: repaired.Named) -> str:
    """The first line of a named test: its criterion's number and text, its command, and each
    base commit whose run named it."""
    criterion = repaired.criterion_of(record, test.criterion)
    text = f'"{criterion.text}"' if criterion else "no longer among the criteria"
    bases = ", then ".join(base[:SHORT] for base in test.bases)
    gone = GONE if repaired.on_line(record, test) is None else ""
    return (
        f"- criterion {test.criterion}, {text}: `{test.command}`, broken by the base at "
        f"{bases}{gone}"
    )


def test_lines(record: Record, facts: Facts, test: repaired.Named) -> Lines:
    """The lines of one named test: its first line, then each of its files and each file a
    repair added to its line."""
    files = tuple(file_line(facts, path, "") for path in test.files)
    grown = repaired.added(record, test)
    more = tuple(file_line(facts, path, ADDED) for path in grown)
    return (test_line(record, test), *files, *more)


def lines(record: Record, facts: Facts) -> Lines:
    """The lines of each named test; none with no named test."""
    tests = repaired.named(record.landing)
    return tuple(line for test in tests for line in test_lines(record, facts, test))


def block(record: Record, facts: Facts) -> tuple[Block, ...]:
    """The body's part: its lead line and a few lines for each named test, or nothing."""
    shown = lines(record, facts)
    return (Block(lines=(LEAD, "", *shown)),) if shown else ()


def shown_diff(record: Record, facts: Facts, test: repaired.Named) -> Lines:
    """The diff of one named test's files, and of each file a repair added to its line, in a
    fence no line of it can close."""
    paths = (*test.files, *repaired.added(record, test))
    diff = "".join(diff_of(facts, path) for path in paths)
    lead = DIFF_LEAD.format(test.criterion, test.command)
    shown = fenced(diff.rstrip("\n"), "diff") if diff else NONE
    return ("", lead, "", shown)


def fold(record: Record, facts: Facts) -> tuple[Block, ...]:
    """The details' part: the body's lines, then the diff of each named test, in a closed
    fold; nothing with no named test."""
    listed = lines(record, facts)
    if not listed:
        return ()
    shown = (
        line
        for test in repaired.named(record.landing)
        for line in shown_diff(record, facts, test)
    )
    return (pr_folds.fold(PART, (*listed, *shown)),)
