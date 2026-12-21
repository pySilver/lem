"""Keep the accepted tests across edits, rebases and repairs. Compare Git objects,
including modes and deleted files. A later owner approval can select a replacement.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.tasks import ports
from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.records.criteria import Protected

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.criteria.where import Here
    from lem.ports.git import Git
    from lem.records.criteria import Criteria
    from lem.records.criterion import Criterion

FIX = (
    "restore the agreed tests and their commands, or show the correction to the owner "
    "and use lem criteria record SLUG --protect after a new approval"
)


def selection(
    cases: tuple[Criterion, ...], *, within: frozenset[str] | None = None
) -> str:
    """Bind each command and its files to its criterion. To check the original agreement
    during a build, take only the tests whose files it already held."""
    tests = []
    for case in cases:
        chosen = case.tests
        if within is not None:
            chosen = tuple(test for test in chosen if within.issuperset(test.files))
        if chosen:
            tests.append((case.number, chosen))
    return files.digest(msgspec.json.encode(tests))


def kept(criteria: Criteria) -> None:
    """Allow more tests in separate files while the tester finishes the build. Removing
    a test or moving it outside the agreed files drops it from the comparison and fails."""
    saved = criteria.protected
    if saved is None:
        return
    original = selection(criteria.criteria, within=frozenset(saved.paths))
    if original != saved.selection:
        raise Refusal(
            "test-selection", "the agreed test commands or files changed", FIX
        )


def named(cases: tuple[Criterion, ...]) -> tuple[str, ...]:
    """The files each criterion lists for its tests, once each."""
    tests = (test for case in cases for test in case.tests)
    return tuple(sorted({path for test in tests for path in test.files}))


def missing(git: Git, where: Path, tip: str, paths: tuple[str, ...]) -> bool:
    """The anchor must name real files at the committed tip."""
    return any(git.show(where, tip, path) is None for path in paths)


def taken(here: Here, criteria: Criteria) -> Protected:
    """Anyone can add tests after a check of the agreed commands and committed files.
    Only a newer approval by the owner can replace the agreed set."""
    paths = named(criteria.criteria)
    if not paths or not criteria.approvals:
        raise Refusal(
            "no-tests", "the task has no approved criteria with test files", FIX
        )
    approval = criteria.approvals[-1]
    git = ports.bound(here.workspace).git
    tip = git.tip(here.worktree, "HEAD")
    if not tip or missing(git, here.worktree, tip, paths):
        raise Refusal("missing-tests", "the commit lacks a selected test file", FIX)
    prior = criteria.protected
    if prior and (approval.number <= prior.approval or approval.by != "owner"):
        kept(criteria)
        unchanged(git, here.worktree, prior, tip)
        if paths == prior.paths:
            return prior
    return Protected(
        tip=tip,
        approval=approval.number,
        paths=paths,
        selection=selection(criteria.criteria),
    )


def checked(git: Git, where: Path, criteria: Criteria, tip: str | None) -> None:
    """Refuse a new selection, a missing anchor or a changed test before publication."""
    saved = criteria.protected
    if saved is None:
        return
    if selection(criteria.criteria) != saved.selection:
        kept(criteria)
        raise Refusal(
            "test-selection",
            "the task has more tests than its protected set",
            "run lem criteria record SLUG --protect after checking the additional tests",
        )
    unchanged(git, where, saved, tip)


def unchanged(git: Git, where: Path, saved: Protected, tip: str | None) -> None:
    """Check all previously agreed files before extending the set or publishing it."""
    if not tip or git.tip(where, saved.tip) != saved.tip:
        raise Refusal("missing-tests", "the agreed test revision is unavailable", FIX)
    changed = git.changed_paths(where, saved.tip, tip)
    touched = set(changed).intersection(saved.paths)
    if touched:
        raise Refusal(
            "test-changed", f"the agreed test file {min(touched)} changed", FIX
        )
