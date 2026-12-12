"""The criteria's tests that the base broke, as the pull request lists them
(`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, criterion 8 and task 3).

Each comes from the landing's record (`Landing.base_broken`), one for each criterion and command,
however often Lem named it: its files as Lem named it, the files a repair added to its line at
the tip, as the checks took the plan into the record, and each base whose run named it. Its diff
runs from the base the request lands on to its tip (`git diff BASE...TIP`), split here by file,
so that no rebase and no resolution of a conflict cuts a part of it.

One fact of it makes the request not green (`green_checks.dropped`): a named test whose command
is no longer on its criterion's test lines, since a repair builder may change those lines after
the polish pass and the request's green is the one place a dropped proof shows; save a test the
newest review named out of reach, which the landing deletes.
"""

import re
from typing import TYPE_CHECKING

from lem.model.landing.propose_facts import FileDiff
from lem.records.base import Frozen, Sha
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.criterion import Criterion, CriterionTest
    from lem.records.record import Record

# Where each file of git's diff starts, as `git diff` writes its first line.
HEADER = "diff --git "
FILES = re.compile(f"(?m)^(?={HEADER})")
HUNK = "@@"


class Named(Frozen, frozen=True, kw_only=True):
    """One criterion's test that Lem named as broken by the base: its criterion, its command,
    its files as Lem named it, and the base of each run that named it, oldest first."""

    criterion: int
    command: str
    files: tuple[str, ...] = ()
    bases: tuple[Sha, ...] = ()


def merged(found: Named, files: tuple[str, ...], base: Sha) -> Named:
    """`found` with the files and the base of one more entry of the same test."""
    more = tuple(path for path in files if path not in found.files)
    bases = found.bases if base in found.bases else (*found.bases, base)
    return Named(
        criterion=found.criterion,
        command=found.command,
        files=(*found.files, *more),
        bases=bases,
    )


def named(landing: Landing | None) -> tuple[Named, ...]:
    """Each test the landing named as broken by the base, once, in the order Lem first named
    it."""
    tests: dict[tuple[int, str], Named] = {}
    for entry in (landing or Landing()).base_broken:
        key = (entry.criterion, entry.command)
        first = tests.get(key) or Named(
            criterion=entry.criterion, command=entry.command
        )
        tests[key] = merged(first, entry.files, entry.base)
    return tuple(tests.values())


def criterion_of(record: Record, number: int) -> Criterion | None:
    """The criterion `number` of the record, None when it is no longer there."""
    criteria = record.task.criteria.criteria
    return next((found for found in criteria if found.number == number), None)


def on_line(record: Record, test: Named) -> CriterionTest | None:
    """The test line of `test`'s criterion that holds its command, None when none does."""
    criterion = criterion_of(record, test.criterion)
    tests = criterion.tests if criterion else ()
    return next((line for line in tests if line.command == test.command), None)


def added(record: Record, test: Named) -> tuple[str, ...]:
    """The files of `test`'s line that are not among the files Lem named: those a repair
    added to it."""
    line = on_line(record, test)
    files = line.files if line else ()
    return tuple(path for path in files if path not in test.files)


def paths(record: Record) -> tuple[str, ...]:
    """Every file of the named tests and every file a repair added to their lines, once."""
    found = (
        path
        for test in named(record.landing)
        for path in (*test.files, *added(record, test))
    )
    return tuple(dict.fromkeys(found))


def gone(record: Record) -> tuple[Named, ...]:
    """The named tests whose command is no longer on their criterion's test lines."""
    return tuple(
        test for test in named(record.landing) if on_line(record, test) is None
    )


def sections(patch: str) -> tuple[str, ...]:
    """The diff of each file of `patch`, as git wrote it."""
    return tuple(part for part in FILES.split(patch) if part.startswith(HEADER))


def holds(section: str, path: str) -> bool:
    """Whether the diff of one file `section` is the diff of `path`: its first line names it
    as the newer side."""
    first = section.partition("\n")[0]
    return first.endswith(f" b/{path}")


def split(patch: str, files: tuple[str, ...]) -> tuple[FileDiff, ...]:
    """The diff of each of `files` in `patch`, empty for a file the patch does not change."""
    found = sections(patch)
    return tuple(file_diff(found, path) for path in files)


def file_diff(found: tuple[str, ...], path: str) -> FileDiff:
    """The diff of `path` among the diffs of files `found`, empty when none is its."""
    diff = "".join(part for part in found if holds(part, path))
    return FileDiff(path=path, diff=diff)


def changes(section: str) -> tuple[str, ...]:
    """The lines of the hunks of one file's diff, after its header."""
    lines = section.splitlines()
    first = next(
        (index for index, line in enumerate(lines) if line.startswith(HUNK)),
        len(lines),
    )
    return tuple(lines[first:])


def counted(diff: str) -> tuple[int, int]:
    """The lines the diff of a file adds and the lines it removes."""
    lines = tuple(line for section in sections(diff) for line in changes(section))
    plus = sum(1 for line in lines if line.startswith("+"))
    minus = sum(1 for line in lines if line.startswith("-"))
    return plus, minus
