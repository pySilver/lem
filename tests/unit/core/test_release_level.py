"""Criterion 2 of docs/plans/2026-12-08-landing-stops-at-its-first-red-level.md: the version
comparison and the marketplace's tag are the cases of the release level. Only step 2 of "A
release" in AGENTS.md runs it, after the version changes. A full run and a landing leave it out.
"""

from typing import TYPE_CHECKING

import levels
from unit.core.scratch import CARDS, ROOT, TESTS, choice_of

if TYPE_CHECKING:
    from pathlib import Path


def test_the_release_level_runs_alone_and_neither_a_full_run_nor_a_landing_runs_it(
    tmp_path: Path,
) -> None:
    # The version comparison runs only in step 2 of "A release", after the version changes, so
    # neither the full run of step 1 nor a task's landing holds it.
    folder = str(TESTS / "release")
    assert "release" in levels.LEVELS
    assert levels.selection(TESTS, "release", []) == [folder]
    assert "release" not in [name for name, _ in levels.full_levels(TESTS)]
    for level in ("full", "landing"):
        assert folder not in levels.selection(TESTS, level, [])
    changed = choice_of(tmp_path, "tests/release/test_version.py", *CARDS)
    assert "release" not in changed.names
    unread = levels.chosen(levels.Diff(why="it could not read the base"), ROOT)
    assert "release" not in unread.names


# The two scratch cases ran the real release checks with the checkout's .venv. A stale install
# could then fail the landing's unit level. The checks run in tests/release/test_version.py.
